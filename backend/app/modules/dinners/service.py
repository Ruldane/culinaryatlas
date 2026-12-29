"""Two kitchens, one dish, one clock."""

from datetime import UTC, datetime, timedelta
from typing import Literal
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.errors import ApiError
from app.modules.accounts.models import Profile, User
from app.modules.accounts.secrets import hash_token, new_token
from app.modules.catalog.models import Recipe, RecipeVersion
from app.modules.catalog.reading import find_public, is_public, summarize
from app.modules.dinners.models import Dinner
from app.modules.dinners.schemas import (
    DinnerCreated,
    GuestProgress,
    NewDinner,
    PlannedDinner,
    Progress,
    Room,
    Seat,
)
from app.modules.ideas.timeline import make_timeline
from app.modules.notifications.models import Kind
from app.modules.notifications.service import notify

MOST_DINNERS = 20
FURTHEST = timedelta(days=60)


def plan_dinner(db: Session, user: User, wanted: NewDinner) -> DinnerCreated:
    """Invite one other kitchen. The link is the invitation."""
    _check_hour(wanted.serve_at)
    # Locked, so that two requests together cannot pass the limit.
    db.get_one(User, user.id, with_for_update={"of": User})
    planned = select(func.count()).where(Dinner.user_id == user.id)
    if (db.scalar(planned) or 0) >= MOST_DINNERS:
        raise ApiError(409, "too_many_dinners", "Delete an old dinner first.")
    recipe, _ = find_public(db, wanted.slug)
    secret = new_token()
    dinner = Dinner(
        user_id=user.id, recipe_id=recipe.id, link_hash=hash_token(secret), serve_at=wanted.serve_at
    )
    db.add(dinner)
    db.flush()
    db.refresh(dinner)
    return DinnerCreated(dinner=describe_room(db, dinner, "host"), secret=secret)


def find_dinner(db: Session, user_id: UUID, dinner_id: UUID) -> Dinner:
    """Return a dinner of its host. Locked: the other kitchen may write at the same time."""
    dinner = db.get(Dinner, dinner_id, with_for_update=True)
    if dinner is None or dinner.user_id != user_id:
        raise ApiError(404, "not_found", "This dinner does not exist.")
    return dinner


def find_by_link(db: Session, secret: str) -> Dinner:
    """Return the dinner that a link opens."""
    query = select(Dinner).join(User, User.id == Dinner.user_id)
    dinner = db.scalar(
        query.where(
            Dinner.link_hash == hash_token(secret), User.status == "active"
        ).with_for_update(of=Dinner)
    )
    if dinner is None:
        raise ApiError(404, "not_found", "This link does not open a dinner.")
    return dinner


def list_dinners(db: Session, user_id: UUID) -> list[PlannedDinner]:
    """Return the dinners whose recipe is still public."""
    rows = db.execute(
        select(Dinner, Recipe.slug, RecipeVersion)
        .join(Recipe, Recipe.id == Dinner.recipe_id)
        .join(RecipeVersion, RecipeVersion.id == Recipe.published_version_id)
        .where(Dinner.user_id == user_id, is_public())
        .order_by(Dinner.serve_at.desc(), Dinner.id.desc())
    )
    return [
        PlannedDinner(
            id=dinner.id,
            recipe=summarize(slug, version),
            serve_at=dinner.serve_at,
            guest_name=dinner.guest_name,
            guest_joined=dinner.guest_joined,
        )
        for dinner, slug, version in rows
    ]


def renew_link(dinner: Dinner) -> str:
    """Give another secret. The old link stops at once."""
    secret = new_token()
    dinner.link_hash = hash_token(secret)
    return secret


def move_dinner(dinner: Dinner, minutes: int) -> None:
    """Change the hour for both kitchens."""
    serve_at = dinner.serve_at + timedelta(minutes=minutes)
    _check_hour(serve_at)
    dinner.serve_at = serve_at


def note_host(db: Session, dinner: Dinner, change: Progress) -> Room:
    """Write down where the host is."""
    if change.steps_done is not None:
        dinner.host_steps = change.steps_done
    if change.seated is not None:
        dinner.host_seated = change.seated
    return _checked_room(db, dinner, "host")


def note_guest(db: Session, dinner: Dinner, change: GuestProgress) -> Room:
    """Write down where the guest is. The first time, the host learns that they are there."""
    if change.name is not None:
        dinner.guest_name = change.name
    if change.steps_done is not None:
        dinner.guest_steps = change.steps_done
    if change.seated is not None:
        dinner.guest_seated = change.seated
    if not dinner.guest_joined:
        dinner.guest_joined = True
        notify(db, dinner.user_id, Kind.DINNER, recipe_id=dinner.recipe_id)
    return _checked_room(db, dinner, "guest")


def describe_room(db: Session, dinner: Dinner, mine: Literal["host", "guest"]) -> Room:
    """Return what both kitchens see."""
    slug, name = db.execute(
        select(Recipe.slug, Profile.display_name)
        .join(Profile, Profile.user_id == dinner.user_id)
        .where(Recipe.id == dinner.recipe_id)
    ).one()
    timeline = make_timeline(db, [slug])
    return Room(
        id=dinner.id,
        recipe=timeline.recipes[0],
        serve_at=dinner.serve_at,
        now=datetime.now(UTC),
        seconds=timeline.seconds,
        steps=timeline.steps,
        host=Seat(name=name, joined=True, steps_done=dinner.host_steps, seated=dinner.host_seated),
        guest=Seat(
            name=dinner.guest_name,
            joined=dinner.guest_joined,
            steps_done=dinner.guest_steps,
            seated=dinner.guest_seated,
        ),
        mine=mine,
    )


def _checked_room(db: Session, dinner: Dinner, mine: Literal["host", "guest"]) -> Room:
    room = describe_room(db, dinner, mine)
    if max(room.host.steps_done, room.guest.steps_done) > len(room.steps):
        raise ApiError(422, "invalid_request", "The recipe has fewer steps.", fields=["steps_done"])
    return room


def _check_hour(serve_at: datetime) -> None:
    now = datetime.now(UTC)
    if not now < serve_at < now + FURTHEST:
        raise ApiError(
            422, "invalid_request", "Choose an hour in the next 60 days.", fields=["serve_at"]
        )
