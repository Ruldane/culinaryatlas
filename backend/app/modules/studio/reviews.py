"""Decide which recipes readers see. Every decision leaves a trace."""

from collections.abc import Sequence
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.core.errors import ApiError
from app.modules.accounts.models import User
from app.modules.catalog.models import Country, Recipe, RecipeCountry, RecipeVersion
from app.modules.catalog.publication import publish, restore, retract
from app.modules.notifications.models import Kind
from app.modules.notifications.service import notify
from app.modules.studio.models import Decision, DraftStatus, RecipeDraft, RecipeReview
from app.modules.studio.service import release


def list_waiting(db: Session, country: str | None) -> list[tuple[RecipeDraft, RecipeVersion]]:
    """Return the recipes that wait, the oldest first."""
    query = (
        select(RecipeDraft, RecipeVersion)
        .join(RecipeVersion, RecipeVersion.id == RecipeDraft.submitted_version_id)
        .options(selectinload(RecipeVersion.countries), selectinload(RecipeVersion.photo))
        .order_by(RecipeDraft.updated_at, RecipeDraft.recipe_id)
        .limit(200)
    )
    if country:
        query = query.where(RecipeVersion.countries.any(Country.code == country))
    return [(draft, version) for draft, version in db.execute(query)]


def count_waiting(db: Session) -> tuple[int, list[tuple[str, str, int]]]:
    """Return how many recipes wait, and how many for each country."""
    waits = RecipeDraft.submitted_version_id.is_not(None)
    total = db.scalar(select(func.count()).select_from(RecipeDraft).where(waits)) or 0
    rows = db.execute(
        select(Country.code, Country.name, func.count())
        .join(RecipeCountry, RecipeCountry.country_code == Country.code)
        .join(RecipeDraft, RecipeDraft.submitted_version_id == RecipeCountry.version_id)
        .group_by(Country.code, Country.name)
        .order_by(Country.name)
    )
    return total, [(code, name, count) for code, name, count in rows]


def list_hidden(db: Session) -> list[tuple[Recipe, RecipeVersion]]:
    """Return the recipes that an administrator has hidden, the latest first."""
    query = (
        select(Recipe, RecipeVersion)
        .join(RecipeVersion, RecipeVersion.id == Recipe.published_version_id)
        .where(Recipe.retracted_at.is_not(None))
        .order_by(Recipe.retracted_at.desc())
        .limit(200)
    )
    return [(recipe, version) for recipe, version in db.execute(query)]


def find_waiting(
    db: Session, recipe_id: UUID, version_id: UUID | None = None
) -> tuple[RecipeDraft, RecipeVersion]:
    """Return a waiting recipe. With a version, refuse if the cook sent another one since."""
    draft = db.scalar(
        select(RecipeDraft)
        .where(RecipeDraft.recipe_id == recipe_id)
        .with_for_update(of=RecipeDraft)
        .execution_options(populate_existing=True)
    )
    if draft is None or draft.submitted_version_id is None:
        raise ApiError(404, "not_found", "This recipe is not waiting for approval.")
    if version_id and draft.submitted_version_id != version_id:
        raise ApiError(409, "review_changed", "The cook has sent another version.")
    return draft, db.get_one(RecipeVersion, draft.submitted_version_id)


def _record(
    db: Session, admin: User, recipe_id: UUID, title: str, decision: Decision, note: str | None
) -> None:
    db.add(
        RecipeReview(
            recipe_id=recipe_id, title=title, reviewer_id=admin.id, decision=decision, note=note
        )
    )
    db.flush()


def _tell(db: Session, recipe: Recipe, kind: Kind) -> None:
    if recipe.owner_id:
        notify(db, recipe.owner_id, kind, recipe_id=recipe.id)


def approve(db: Session, admin: User, recipe_id: UUID, version_id: UUID) -> Recipe:
    """Show the waiting version to the readers."""
    draft, version = find_waiting(db, recipe_id, version_id)
    publish(db, draft.recipe, version)
    release(db, draft, DraftStatus.PUBLISHED)
    _record(db, admin, recipe_id, version.title, Decision.APPROVED, None)
    _tell(db, draft.recipe, Kind.APPROVED)
    return draft.recipe


def approve_many(db: Session, admin: User, seen: Sequence[tuple[UUID, UUID]]) -> list[UUID]:
    """Publish the versions that the administrator has seen. Return those that were left."""
    left = []
    for recipe_id, version_id in seen:
        try:
            approve(db, admin, recipe_id, version_id)
        except ApiError:
            left.append(recipe_id)
    return left


def send_back(db: Session, admin: User, recipe_id: UUID, version_id: UUID, note: str) -> None:
    """Return a recipe to its cook, with the reason."""
    draft, version = find_waiting(db, recipe_id, version_id)
    _record(db, admin, recipe_id, version.title, Decision.RETURNED, note)
    release(db, draft, DraftStatus.RETURNED)
    draft.note = note
    db.flush()
    _tell(db, draft.recipe, Kind.RETURNED)


def change_visibility(
    db: Session, admin: User, slug: str, visible: bool, note: str
) -> Recipe | None:
    """Hide a published recipe at once, or show it again. Return it if something changed."""
    recipe = db.scalar(select(Recipe).where(Recipe.slug == slug).with_for_update())
    if recipe is None or recipe.published_version_id is None:
        raise ApiError(404, "not_found", "This recipe does not exist.")
    if visible == (recipe.retracted_at is None):
        return None
    if visible:
        restore(db, recipe)
    else:
        retract(db, recipe)
    title = db.get_one(RecipeVersion, recipe.published_version_id).title
    decision = Decision.RESTORED if visible else Decision.RETRACTED
    _record(db, admin, recipe.id, title, decision, note)
    return recipe
