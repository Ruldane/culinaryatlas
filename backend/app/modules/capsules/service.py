"""Seal a capsule, wait for its day, open it."""

from datetime import UTC, datetime, timedelta
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.errors import ApiError
from app.infrastructure.storage import FileStore
from app.modules.accounts.models import Profile, User
from app.modules.accounts.secrets import hash_token, new_token
from app.modules.capsules.models import Capsule
from app.modules.capsules.schemas import CapsuleItem, CapsuleSealed, HeldCapsule, NewCapsule
from app.modules.capsules.voice import forget_voice, keep_voice
from app.modules.catalog.models import Recipe, RecipeVersion
from app.modules.catalog.reading import find_public, is_public, summarize
from app.modules.catalog.schemas import RecipeSummary
from app.modules.household.pantry import today
from app.modules.notifications.models import Kind
from app.modules.notifications.service import notify

MOST_CAPSULES = 50
FURTHEST = timedelta(days=30 * 366)
# Then the jar is really closed.
STILL_WARM = timedelta(hours=1)


def seal(db: Session, user: User, wanted: NewCapsule) -> CapsuleSealed:
    """Close the capsule. From now on, its author waits like everyone."""
    if not today() < wanted.opens_on <= today() + FURTHEST:
        raise ApiError(
            422, "invalid_request", "Choose a day of the next 30 years.", fields=["opens_on"]
        )
    # Locked, so that two requests together cannot pass the limit.
    db.get_one(User, user.id, with_for_update={"of": User})
    count = select(func.count()).where(Capsule.user_id == user.id)
    if (db.scalar(count) or 0) >= MOST_CAPSULES:
        raise ApiError(409, "too_many_capsules", "Delete an old capsule first.")
    recipe = find_public(db, wanted.slug)[0] if wanted.slug else None
    secret = new_token()
    capsule = Capsule(
        user_id=user.id,
        recipe_id=recipe.id if recipe else None,
        link_hash=hash_token(secret),
        recipient=wanted.to,
        words=wanted.words,
        opens_on=wanted.opens_on,
    )
    db.add(capsule)
    db.flush()
    return CapsuleSealed(capsule=describe(db, capsule), secret=secret)


def add_voice(db: Session, store: FileStore, capsule: Capsule, content: bytes) -> CapsuleItem:
    """Add the recording, once, while the wax is warm."""
    if capsule.voice_key or capsule.created_at < datetime.now(UTC) - STILL_WARM:
        raise ApiError(409, "capsule_sealed", "This capsule is already closed.")
    keep_voice(store, capsule, content)
    db.flush()
    return describe(db, capsule)


def list_capsules(db: Session, user_id: UUID) -> list[CapsuleItem]:
    """Return the capsules of their author."""
    rows = db.scalars(
        select(Capsule).where(Capsule.user_id == user_id).order_by(Capsule.opens_on, Capsule.id)
    )
    return [describe(db, capsule) for capsule in rows.all()]


def find_capsule(db: Session, user_id: UUID, capsule_id: UUID) -> Capsule:
    """Return a capsule of its author."""
    capsule = db.get(Capsule, capsule_id, with_for_update=True)
    if capsule is None or capsule.user_id != user_id:
        raise ApiError(404, "not_found", "This capsule does not exist.")
    return capsule


def find_by_link(db: Session, secret: str) -> Capsule:
    """Return the capsule that a link leads to."""
    capsule = db.scalar(
        select(Capsule)
        .join(User, User.id == Capsule.user_id)
        .where(Capsule.link_hash == hash_token(secret), User.status == "active")
    )
    if capsule is None:
        raise ApiError(404, "not_found", "This link does not lead to a capsule.")
    return capsule


def read_voice(store: FileStore, capsule: Capsule) -> tuple[bytes, str]:
    """Return the recording and its type, when the day has come."""
    if not is_open(capsule):
        raise ApiError(403, "too_early", "The day of this capsule has not come.")
    content = store.get(capsule.voice_key) if capsule.voice_key else None
    if content is None or capsule.voice_type is None:
        raise ApiError(404, "not_found", "This capsule has no voice.")
    return content, capsule.voice_type


def renew_link(capsule: Capsule) -> str:
    """Give another secret. The old link stops at once."""
    secret = new_token()
    capsule.link_hash = hash_token(secret)
    return secret


def delete_capsule(db: Session, capsule: Capsule) -> None:
    """Forget a capsule, open or not, with its voice."""
    forget_voice(db, capsule)
    db.delete(capsule)


def delete_all(db: Session, user_id: UUID) -> None:
    """Forget the capsules of an account that closes. Their files need it: no key leads there."""
    for capsule in db.scalars(select(Capsule).where(Capsule.user_id == user_id)).all():
        delete_capsule(db, capsule)


def announce(db: Session) -> None:
    """Tell the authors whose capsule opens today. Each one is told once."""
    ready = select(Capsule).where(Capsule.opens_on <= today(), Capsule.announced_at.is_(None))
    for capsule in db.scalars(ready.with_for_update(skip_locked=True)).all():
        capsule.announced_at = datetime.now(UTC)
        notify(db, capsule.user_id, Kind.CAPSULE)


def is_open(capsule: Capsule) -> bool:
    """Tell whether the day has come, by the clock of the server."""
    return capsule.opens_on <= today()


def read_held(db: Session, capsule: Capsule) -> HeldCapsule:
    """Return what the holder of the link reads."""
    return HeldCapsule.model_validate(describe(db, capsule).model_dump())


def describe(db: Session, capsule: Capsule) -> CapsuleItem:
    """Return a capsule. What it holds stays out until its day."""
    opened = is_open(capsule)
    sender = db.scalar(select(Profile.display_name).where(Profile.user_id == capsule.user_id))
    return CapsuleItem(
        id=capsule.id,
        to=capsule.recipient,
        sender=sender or "",
        opens_on=capsule.opens_on,
        sealed_at=capsule.created_at,
        open=opened,
        has_voice=capsule.voice_key is not None,
        words=capsule.words if opened else None,
        recipe=_find_dish(db, capsule.recipe_id) if opened else None,
    )


def _find_dish(db: Session, recipe_id: UUID | None) -> RecipeSummary | None:
    row = db.execute(
        select(Recipe.slug, RecipeVersion)
        .join(RecipeVersion, RecipeVersion.id == Recipe.published_version_id)
        .where(Recipe.id == recipe_id, is_public())
    ).one_or_none()
    return summarize(row[0], row[1]) if row else None
