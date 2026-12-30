"""Write a recipe: drafts, sending for approval, withdrawal and deletion."""

import secrets
from typing import Any
from uuid import UUID

from sqlalchemy import delete, func, or_, select
from sqlalchemy.orm import Session

from app.core.errors import ApiError
from app.modules.accounts.models import User
from app.modules.catalog.estimates import ask_for_estimates
from app.modules.catalog.models import Origin, Recipe, RecipePhoto, RecipeVersion
from app.modules.catalog.publication import add_version
from app.modules.media.models import MediaAsset
from app.modules.media.service import remove_assets
from app.modules.studio.content import DraftContent, complete, from_version
from app.modules.studio.models import DraftStatus, RecipeDraft
from app.modules.studio.photos import find_asset

MAX_RECIPES = 500


def create_draft(
    db: Session,
    owner_id: UUID | None,
    content: DraftContent | None = None,
    *,
    origin: Origin = Origin.USER,
    source: dict[str, Any] | None = None,
    parent: RecipeVersion | None = None,
) -> RecipeDraft:
    """Start a recipe. It gets its public address when it is published."""
    if owner_id:
        count = select(func.count()).select_from(Recipe).where(Recipe.owner_id == owner_id)
        if (db.scalar(count) or 0) >= MAX_RECIPES:
            raise ApiError(409, "too_many_recipes", "Delete a recipe before adding another one.")
    recipe = Recipe(slug=f"draft-{secrets.token_hex(8)}", owner_id=owner_id)
    db.add(recipe)
    db.flush()
    draft = RecipeDraft(
        recipe=recipe,
        origin=origin,
        source=source,
        parent_version_id=parent.id if parent else None,
        status=DraftStatus.EDITING,
        revision=1,
    )
    _write(draft, content or DraftContent())
    db.add(draft)
    db.flush()
    return draft


def _write(draft: RecipeDraft, content: DraftContent) -> None:
    draft.content = content.model_dump(mode="json")
    draft.media_id = content.photo.media_id if content.photo else None
    draft.updated_at = func.now()


def _may_edit(recipe: Recipe, user: User) -> bool:
    """A cook edits their recipes. Administrators look after those without a cook."""
    if recipe.owner_id is None:
        return user.is_administrator
    return recipe.owner_id == user.id


def list_drafts(db: Session, user: User) -> list[RecipeDraft]:
    """Return the recipes of a cook, the latest changes first."""
    query = select(RecipeDraft).join(RecipeDraft.recipe).where(Recipe.owner_id == user.id)
    return list(db.scalars(query.order_by(RecipeDraft.updated_at.desc())))


def find_draft(db: Session, user: User, recipe_id: UUID) -> RecipeDraft:
    """Return a draft that this person may edit, and hold it until the change is stored."""
    draft = db.scalar(
        select(RecipeDraft)
        .where(RecipeDraft.recipe_id == recipe_id)
        .with_for_update(of=RecipeDraft)
        .execution_options(populate_existing=True)
    )
    if draft is None or not _may_edit(draft.recipe, user):
        raise ApiError(404, "not_found", "This recipe does not exist.")
    return draft


def open_published(db: Session, user: User, slug: str) -> RecipeDraft:
    """Return the draft of a published recipe. The first time, it holds the published words."""
    recipe = db.scalar(select(Recipe).where(Recipe.slug == slug).with_for_update())
    if recipe is None or not _may_edit(recipe, user):
        raise ApiError(404, "not_found", "This recipe does not exist.")
    draft = db.get(RecipeDraft, recipe.id)
    if draft:
        return draft
    version = db.get_one(RecipeVersion, recipe.published_version_id)
    draft = RecipeDraft(
        recipe=recipe,
        origin=version.origin,
        source=copy_source(version),
        parent_version_id=version.parent_version_id,
        status=DraftStatus.PUBLISHED,
        revision=1,
    )
    _write(draft, from_version(version))
    db.add(draft)
    db.flush()
    return draft


def copy_source(version: RecipeVersion) -> dict[str, Any] | None:
    """Return the credits of an import, for the next version."""
    if version.source is None:
        return None
    names = ("title", "url", "attribution", "license", "license_url", "revision", "changes")
    values: dict[str, Any] = {name: getattr(version.source, name) for name in names}
    return values | {"retrieved_at": version.source.retrieved_at.isoformat()}


def save_draft(
    db: Session, user: User, draft: RecipeDraft, content: DraftContent, revision: int
) -> None:
    """Replace the words, unless another page saved something in between."""
    _refuse_submitted(draft)
    if draft.revision != revision:
        raise ApiError(409, "draft_changed", "This recipe was changed in another page.")
    if content.photo and content.photo.media_id != draft.media_id:
        find_asset(db, content.photo.media_id, user)
        _refuse_borrowed(db, content.photo.media_id, user)
    _write(draft, content)
    draft.revision += 1
    draft.status = DraftStatus.EDITING
    draft.note = None
    db.flush()


def _refuse_borrowed(db: Session, media_id: UUID, user: User) -> None:
    """Refuse the photo of another cook, even a public one."""
    if db.get_one(MediaAsset, media_id).owner_id != user.id and not user.is_administrator:
        raise ApiError(404, "not_found", "This photo does not exist.")


def _refuse_submitted(draft: RecipeDraft) -> None:
    if draft.status == DraftStatus.SUBMITTED:
        raise ApiError(409, "draft_submitted", "This recipe is waiting for approval.")


def submit(db: Session, draft: RecipeDraft) -> None:
    """Freeze the words in a new version, for the administrator to read."""
    _refuse_submitted(draft)
    content = complete(DraftContent.model_validate(draft.content), draft.source)
    version = add_version(db, draft.recipe, content, Origin(draft.origin), draft.parent_version_id)
    ask_for_estimates(db, version)
    draft.submitted_version_id = version.id
    draft.status = DraftStatus.SUBMITTED
    draft.note = None
    draft.updated_at = func.now()
    db.flush()


def withdraw(db: Session, draft: RecipeDraft) -> None:
    """Take a recipe back from the queue, to change it again."""
    if draft.status != DraftStatus.SUBMITTED:
        raise ApiError(409, "draft_not_submitted", "This recipe is not waiting for approval.")
    release(db, draft, DraftStatus.EDITING)


def release(db: Session, draft: RecipeDraft, status: DraftStatus) -> None:
    """End the wait and drop the version that nobody published."""
    version_id = draft.submitted_version_id
    draft.submitted_version_id = None
    draft.status = status
    draft.updated_at = func.now()
    db.flush()
    if status != DraftStatus.PUBLISHED:
        db.execute(delete(RecipeVersion).where(RecipeVersion.id == version_id))


def delete_recipe(db: Session, draft: RecipeDraft) -> None:
    """Delete a recipe, all its versions and its photos."""
    recipe = draft.recipe
    versions = select(RecipeVersion.id).where(RecipeVersion.recipe_id == recipe.id)
    used = select(RecipePhoto.media_id).where(RecipePhoto.version_id.in_(versions))
    photos = list(
        db.scalars(
            select(MediaAsset).where(or_(MediaAsset.id.in_(used), MediaAsset.id == draft.media_id))
        )
    )
    recipe.published_version_id = None
    draft.submitted_version_id = None
    draft.status = DraftStatus.EDITING
    db.flush()
    db.expunge(draft)
    db.delete(recipe)
    db.flush()
    elsewhere = set(
        db.scalars(select(RecipePhoto.media_id).union_all(select(RecipeDraft.media_id)))
    )
    remove_assets(db, [photo for photo in photos if photo.id not in elsewhere])
