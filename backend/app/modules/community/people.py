"""Who follows whom, who blocks whom, and who may write to whom."""

from uuid import UUID

from sqlalchemy import ColumnElement, and_, delete, exists, func, or_, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import InstrumentedAttribute, Session

from app.core.errors import ApiError
from app.modules.accounts.models import Profile, User
from app.modules.accounts.service import find_profile
from app.modules.catalog.models import Recipe
from app.modules.catalog.reading import is_public
from app.modules.community.models import Block, CommunitySettings, Follow, MessagesFrom
from app.modules.community.schemas import Cook, Relation
from app.modules.notifications.models import Kind
from app.modules.notifications.service import notify


def describe_cook(db: Session, handle: str) -> Cook:
    """Return the public page of a person."""
    profile = find_profile(db, handle)
    followers = select(func.count()).where(Follow.followed_id == profile.user_id)
    recipes = select(func.count()).where(Recipe.owner_id == profile.user_id, is_public())
    return Cook(
        handle=profile.handle,
        display_name=profile.display_name,
        biography=profile.biography,
        follower_count=db.scalar(followers) or 0,
        recipe_count=db.scalar(recipes) or 0,
    )


def find_other(db: Session, user: User, handle: str) -> UUID:
    """Return someone who is not the person asking."""
    other = find_profile(db, handle).user_id
    if other == user.id:
        raise ApiError(409, "same_person", "This is your own name.")
    return other


def are_apart(one: InstrumentedAttribute[UUID] | UUID, other: UUID) -> ColumnElement[bool]:
    """Tell whether one of two people blocks the other. Neither learns which one."""
    return exists().where(
        or_(
            and_(Block.blocker_id == one, Block.blocked_id == other),
            and_(Block.blocker_id == other, Block.blocked_id == one),
        )
    )


def check_together(db: Session, user_id: UUID, other: UUID) -> None:
    """Refuse what would bring back together two people that a block keeps apart."""
    if db.scalar(select(are_apart(user_id, other))):
        raise ApiError(403, "not_possible", "This is not possible with this person.")


def describe_relation(db: Session, user: User, handle: str) -> Relation:
    """Return what the person has decided about another one."""
    other = find_profile(db, handle).user_id
    return Relation(
        myself=other == user.id,
        following=db.get(Follow, (user.id, other)) is not None,
        blocked=db.get(Block, (user.id, other)) is not None,
        may_write=other != user.id and may_start(db, user.id, other),
    )


def follow(db: Session, user: User, handle: str) -> None:
    """See the new recipes of a cook. Doing it twice changes nothing."""
    other = find_other(db, user, handle)
    check_together(db, user.id, other)
    added = db.scalar(
        insert(Follow)
        .values(follower_id=user.id, followed_id=other)
        .on_conflict_do_nothing()
        .returning(Follow.followed_id)
    )
    if added:
        notify(db, other, Kind.FOLLOW, actor_id=user.id)


def unfollow(db: Session, user: User, handle: str) -> None:
    """Stop following. The other one is not told."""
    other = find_other(db, user, handle)
    db.execute(delete(Follow).where(Follow.follower_id == user.id, Follow.followed_id == other))


def block(db: Session, user: User, handle: str) -> None:
    """Keep someone away. Both stop following each other."""
    other = find_other(db, user, handle)
    db.execute(insert(Block).values(blocker_id=user.id, blocked_id=other).on_conflict_do_nothing())
    db.execute(
        delete(Follow).where(
            or_(
                and_(Follow.follower_id == user.id, Follow.followed_id == other),
                and_(Follow.follower_id == other, Follow.followed_id == user.id),
            )
        )
    )


def unblock(db: Session, user: User, handle: str) -> None:
    """Allow someone again. Nobody follows anybody until they ask."""
    other = find_other(db, user, handle)
    db.execute(delete(Block).where(Block.blocker_id == user.id, Block.blocked_id == other))


def list_blocked(db: Session, user: User) -> list[Profile]:
    """Return the people that this person keeps away."""
    query = (
        select(Profile)
        .join(Block, Block.blocked_id == Profile.user_id)
        .where(Block.blocker_id == user.id)
        .order_by(func.lower(Profile.display_name))
    )
    return list(db.scalars(query))


def list_following(db: Session, user: User) -> list[Profile]:
    """Return the cooks that a person follows."""
    query = (
        select(Profile)
        .join(Follow, Follow.followed_id == Profile.user_id)
        .join(User, User.id == Profile.user_id)
        .where(Follow.follower_id == user.id, User.status == "active")
        .order_by(func.lower(Profile.display_name))
    )
    return list(db.scalars(query))


def read_messages_from(db: Session, user_id: UUID) -> MessagesFrom:
    """Return who may write to a person."""
    row = db.get(CommunitySettings, user_id, populate_existing=True)
    return MessagesFrom(row.messages_from) if row else MessagesFrom.NOBODY


def set_messages_from(db: Session, user_id: UUID, value: MessagesFrom) -> None:
    """Change who may write to a person."""
    values = {"messages_from": value}
    statement = insert(CommunitySettings).values(user_id=user_id, **values)
    db.execute(statement.on_conflict_do_update(index_elements=["user_id"], set_=values))


def may_start(db: Session, sender: UUID, recipient: UUID) -> bool:
    """Tell whether a person may write first: a follower, to someone who accepts it."""
    return bool(
        db.scalar(
            select(
                exists().where(Follow.follower_id == sender, Follow.followed_id == recipient)
                & exists().where(
                    CommunitySettings.user_id == recipient,
                    CommunitySettings.messages_from == MessagesFrom.FOLLOWERS,
                )
                & exists().where(User.id == recipient, User.status == "active")
                & ~are_apart(sender, recipient)
            )
        )
    )
