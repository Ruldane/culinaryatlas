"""Find what a report is about, hide it and show it again."""

from dataclasses import dataclass
from uuid import UUID

from sqlalchemy import delete, func, or_, select
from sqlalchemy.orm import Session

from app.core.errors import ApiError
from app.modules.accounts.models import Profile, Role, User, UserSession
from app.modules.accounts.service import find_profile
from app.modules.catalog.models import Recipe, RecipeVersion
from app.modules.catalog.reading import is_public
from app.modules.community.models import Comment
from app.modules.messaging.models import Conversation, Message
from app.modules.moderation.models import Target
from app.modules.studio.reviews import change_visibility

LONGEST_EXCERPT = 2000


@dataclass(frozen=True)
class Found:
    """What was reported: its identifier, who wrote it and what it says."""

    id: UUID
    person_id: UUID | None
    excerpt: str


def find_target(db: Session, reporter: User, target: Target, name: str) -> Found:
    """Return what the person can see and nothing else, so that a report never spies."""
    if target is Target.PERSON:
        profile = find_profile(db, name)
        return Found(
            profile.user_id, profile.user_id, f"{profile.display_name}\n{profile.biography}".strip()
        )
    found = (
        _find_recipe(db, name)
        if target is Target.RECIPE
        else _find_words(db, reporter, target, _read_id(name))
    )
    if found is None:
        raise ApiError(404, "not_found", "This does not exist.")
    return found


def _read_id(name: str) -> UUID:
    try:
        return UUID(name)
    except ValueError:
        raise ApiError(404, "not_found", "This does not exist.") from None


def _find_recipe(db: Session, slug: str) -> Found | None:
    row = db.execute(
        select(Recipe.id, Recipe.owner_id, RecipeVersion.title)
        .join(RecipeVersion, RecipeVersion.id == Recipe.published_version_id)
        .where(Recipe.slug == slug, is_public())
    ).one_or_none()
    return Found(row.id, row.owner_id, row.title) if row else None


def _find_words(db: Session, reporter: User, target: Target, words_id: UUID) -> Found | None:
    if target is Target.COMMENT:
        comment = db.scalar(
            select(Comment)
            .join(Recipe, Recipe.id == Comment.recipe_id)
            .where(Comment.id == words_id, Comment.hidden_at.is_(None), is_public())
        )
        return Found(comment.id, comment.author_id, comment.body) if comment else None
    message = db.scalar(
        select(Message)
        .join(Conversation, Conversation.id == Message.conversation_id)
        .where(
            Message.id == words_id,
            Message.hidden_at.is_(None),
            or_(Conversation.first_id == reporter.id, Conversation.second_id == reporter.id),
        )
    )
    return Found(message.id, message.sender_id, message.body) if message else None


def find_address(db: Session, target: Target, target_id: UUID) -> str | None:
    """Return the public recipe that holds what was reported."""
    recipe_id: UUID | None = target_id if target is Target.RECIPE else None
    if target is Target.COMMENT:
        recipe_id = db.scalar(select(Comment.recipe_id).where(Comment.id == target_id))
    return db.scalar(select(Recipe.slug).where(Recipe.id == recipe_id, is_public()))


def set_visible(
    db: Session, admin: User, target: Target, target_id: UUID, visible: bool, note: str
) -> None:
    """Hide something from everyone at once, or show it again. It may be gone already."""
    if target is Target.RECIPE:
        slug = db.scalar(select(Recipe.slug).where(Recipe.id == target_id))
        if slug:
            change_visibility(db, admin, slug, visible, note)
        return
    words: Comment | Message | None = (
        db.get(Comment, target_id) if target is Target.COMMENT else db.get(Message, target_id)
    )
    if words:
        words.hidden_at = None if visible else func.now()
        db.flush()


def set_active(db: Session, person_id: UUID, active: bool) -> None:
    """Close an account and all its sessions, or open it again."""
    person = db.get_one(User, person_id)
    if person.role == Role.ADMINISTRATOR:
        raise ApiError(409, "administrator_protected", "This person is an administrator.")
    person.status = "active" if active else "disabled"
    if not active:
        db.execute(delete(UserSession).where(UserSession.user_id == person_id))
    db.flush()


def names_of(db: Session, ids: set[UUID | None]) -> dict[UUID, Profile]:
    """Return the names of some people."""
    profiles = db.scalars(select(Profile).where(Profile.user_id.in_(ids - {None})))
    return {profile.user_id: profile for profile in profiles}
