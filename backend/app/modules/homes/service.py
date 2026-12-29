"""Start a home, let someone in, leave."""

from collections.abc import Sequence
from datetime import UTC, datetime, timedelta
from uuid import UUID

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.core.errors import ApiError
from app.modules.accounts.models import Profile, User
from app.modules.accounts.secrets import hash_token, new_token
from app.modules.homes.models import Home, HomeMember
from app.modules.homes.schemas import Door, HomeLink, HomeView, Mate
from app.modules.notifications.models import Kind
from app.modules.notifications.service import notify

MOST_MEMBERS = 8
LINK_LASTS = timedelta(days=7)

Members = Sequence[tuple[HomeMember, Profile]]


def find_home(db: Session, user_id: UUID, *, lock: bool = False) -> Home | None:
    """Return the home of a person."""
    query = select(Home).join(HomeMember, HomeMember.home_id == Home.id)
    query = query.where(HomeMember.user_id == user_id)
    return db.scalar(query.with_for_update(of=Home) if lock else query)


def need_home(db: Session, user_id: UUID) -> Home:
    """Return the home of a person, locked, to change it."""
    home = find_home(db, user_id, lock=True)
    if home is None:
        raise ApiError(404, "not_found", "This person has no home.")
    return home


def read_members(db: Session, home_id: UUID) -> Members:
    """Return the people of a home, the first one first."""
    rows = db.execute(
        select(HomeMember, Profile)
        .join(Profile, Profile.user_id == HomeMember.user_id)
        .where(HomeMember.home_id == home_id)
        .order_by(HomeMember.joined_at, HomeMember.user_id)
    )
    return [(member, profile) for member, profile in rows]


def describe(db: Session, home: Home, user_id: UUID) -> HomeView:
    """Return a home as one of its people sees it."""
    open_link = home.link_until and home.link_until > datetime.now(UTC)
    return HomeView(
        name=home.name,
        members=[
            Mate(
                handle=profile.handle,
                display_name=profile.display_name,
                you=member.user_id == user_id,
                joined_at=member.joined_at,
            )
            for member, profile in read_members(db, home.id)
        ],
        link_until=home.link_until if open_link else None,
    )


def start_home(db: Session, user_id: UUID, name: str) -> Home:
    """Open a home with one person in it."""
    _check_free(db, user_id)
    home = Home(name=name)
    db.add(home)
    db.flush()
    db.add(HomeMember(home_id=home.id, user_id=user_id))
    db.flush()
    return home


def make_link(db: Session, home: Home) -> HomeLink:
    """Make the only link of a home. An older one stops."""
    secret, until = new_token(), datetime.now(UTC) + LINK_LASTS
    home.link_hash, home.link_until = hash_token(secret), until
    db.flush()
    return HomeLink(secret=secret, until=until)


def stop_link(home: Home) -> None:
    """Forget the link."""
    home.link_hash = home.link_until = None


def find_by_link(db: Session, secret: str) -> Home:
    """Return the home that a link opens, locked: two people may push the door at once."""
    home = db.scalar(
        select(Home)
        .where(Home.link_hash == hash_token(secret), Home.link_until > func.now())
        .with_for_update()
    )
    if home is None:
        raise ApiError(404, "not_found", "This link does not open a home.")
    return home


def read_door(db: Session, home: Home) -> Door:
    """Say who lives there."""
    members = read_members(db, home.id)
    return Door(name=home.name, members=[profile.display_name for _, profile in members])


def join_home(db: Session, home: Home, user_id: UUID) -> None:
    """Let someone in, and tell the others. The link has then done its work."""
    _check_free(db, user_id)
    members = read_members(db, home.id)
    if len(members) >= MOST_MEMBERS:
        raise ApiError(409, "home_full", "This home has no place left.")
    # Not the hour of the transaction: the order of the people follows it.
    db.add(HomeMember(home_id=home.id, user_id=user_id, joined_at=func.clock_timestamp()))
    stop_link(home)
    db.flush()
    for member, _ in members:
        notify(db, member.user_id, Kind.HOME, actor_id=user_id)


def leave_home(db: Session, home: Home, user_id: UUID) -> None:
    """Go away with what one wrote. The last one closes the door."""
    db.execute(delete(HomeMember).where(HomeMember.user_id == user_id))
    if not read_members(db, home.id):
        db.delete(home)


def take_out(db: Session, home: Home, user_id: UUID, handle: str) -> None:
    """Take someone out. Only the one who has been there the longest can."""
    members = read_members(db, home.id)
    if members[0][0].user_id != user_id:
        raise ApiError(403, "first_only", "Only the first of the home can do this.")
    found = [member for member, profile in members[1:] if profile.handle == handle]
    if not found:
        raise ApiError(404, "not_found", "Nobody else here has this name.")
    leave_home(db, home, found[0].user_id)


def close_empty(db: Session) -> None:
    """Forget the homes whose last account was deleted."""
    lived_in = select(HomeMember.home_id).where(HomeMember.home_id == Home.id).exists()
    db.execute(delete(Home).where(~lived_in))


def _check_free(db: Session, user_id: UUID) -> None:
    # Locked, so that two requests together do not put one person in two homes.
    db.get_one(User, user_id, with_for_update={"of": User})
    if db.get(HomeMember, user_id) is not None:
        raise ApiError(409, "already_home", "One person has one home. Leave the other first.")
