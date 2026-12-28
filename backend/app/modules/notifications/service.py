"""Tell people what happened, and let them say what they do not want to hear."""

from datetime import datetime
from typing import get_args
from uuid import UUID

from pydantic import BaseModel
from sqlalchemy import func, literal, select, tuple_, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.modules.accounts.models import Profile, User
from app.modules.catalog.cursor import decode_cursor, encode_cursor
from app.modules.catalog.models import Recipe, RecipeVersion
from app.modules.catalog.schemas import AuthorName
from app.modules.notifications.models import Kind, Mutable, MutedKinds, Notification

PAGE = 30


class NotedRecipe(BaseModel):
    """The recipe in question. Without a slug, it is not public now. A draft has no title."""

    id: UUID
    slug: str | None
    title: str | None


class NotificationItem(BaseModel):
    """Something that happened."""

    id: UUID
    kind: Kind
    actor: AuthorName | None
    recipe: NotedRecipe | None
    created_at: datetime
    read: bool


class NotificationPage(BaseModel):
    """One page, the latest first."""

    items: list[NotificationItem]
    next_cursor: str | None


def notify(
    db: Session,
    user_id: UUID,
    kind: Kind,
    actor_id: UUID | None = None,
    recipe_id: UUID | None = None,
) -> None:
    """Add a line, unless the person did it alone, refuses it or has not read the same one."""
    if user_id == actor_id or kind in read_muted(db, user_id):
        return
    db.execute(
        insert(Notification)
        .values(user_id=user_id, kind=kind, actor_id=actor_id, recipe_id=recipe_id)
        .on_conflict_do_update(
            index_elements=["user_id", "kind", "actor_id", "recipe_id"],
            index_where=Notification.read_at.is_(None),
            set_={"created_at": func.now()},
        )
    )


def read_muted(db: Session, user_id: UUID) -> list[Mutable]:
    """Return what a person does not want to hear about."""
    kinds = db.scalar(select(MutedKinds.kinds).where(MutedKinds.user_id == user_id)) or []
    return [kind for kind in get_args(Mutable) if kind in kinds]


def set_muted(db: Session, user_id: UUID, kinds: set[Mutable]) -> None:
    """Change it. What is already there stays."""
    values = {"kinds": sorted(kinds)}
    statement = insert(MutedKinds).values(user_id=user_id, **values)
    db.execute(statement.on_conflict_do_update(index_elements=["user_id"], set_=values))


def count_unread(db: Session, user_id: UUID) -> int:
    """Return how many lines wait."""
    query = select(func.count()).where(
        Notification.user_id == user_id, Notification.read_at.is_(None)
    )
    return db.scalar(query) or 0


def mark_read(
    db: Session, user_id: UUID, kind: Kind | None = None, actor_id: UUID | None = None
) -> None:
    """Mark every line as read, or only those of one kind and one person."""
    query = update(Notification).where(
        Notification.user_id == user_id, Notification.read_at.is_(None)
    )
    if kind:
        query = query.where(Notification.kind == kind, Notification.actor_id == actor_id)
    db.execute(query.values(read_at=func.now()))


def list_notifications(db: Session, user_id: UUID, cursor: str | None) -> NotificationPage:
    """Return one page. What a person who left did is no longer there."""
    title = (
        select(RecipeVersion.title)
        .where(RecipeVersion.recipe_id == Recipe.id)
        .order_by(RecipeVersion.revision.desc())
        .limit(1)
        .scalar_subquery()
    )
    query = (
        select(Notification, Profile, Recipe, title.label("title"))
        .outerjoin(User, User.id == Notification.actor_id)
        .outerjoin(Profile, Profile.user_id == User.id)
        .outerjoin(Recipe, Recipe.id == Notification.recipe_id)
        .where(
            Notification.user_id == user_id,
            Notification.actor_id.is_(None) | (User.status == "active"),
        )
    )
    if cursor is not None:
        place, last_id = decode_cursor(cursor, datetime)
        query = query.where(
            tuple_(Notification.created_at, Notification.id)
            < tuple_(literal(place), literal(last_id))
        )
    rows = db.execute(
        query.order_by(Notification.created_at.desc(), Notification.id.desc()).limit(PAGE + 1)
    ).all()
    shown = rows[:PAGE]
    last = shown[-1][0] if len(rows) > PAGE else None
    return NotificationPage(
        items=[_describe(line, actor, recipe, name) for line, actor, recipe, name in shown],
        next_cursor=encode_cursor(last.created_at, last.id) if last else None,
    )


def _describe(
    line: Notification, actor: Profile | None, recipe: Recipe | None, title: str | None
) -> NotificationItem:
    noted = None
    if recipe:
        public = recipe.published_version_id is not None and recipe.retracted_at is None
        noted = NotedRecipe(id=recipe.id, slug=recipe.slug if public else None, title=title)
    return NotificationItem(
        id=line.id,
        kind=Kind(line.kind),
        actor=AuthorName.model_validate(actor) if actor else None,
        recipe=noted,
        created_at=line.created_at,
        read=line.read_at is not None,
    )
