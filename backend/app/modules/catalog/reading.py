"""Read the published catalog."""

from uuid import UUID

from sqlalchemy import ColumnElement, and_, select
from sqlalchemy.orm import Session

from app.core.errors import ApiError
from app.modules.accounts.models import Profile, User
from app.modules.catalog.models import Recipe, RecipeVersion
from app.modules.catalog.schemas import AuthorName, ParentRecipe, RecipeDetail, RecipeSummary


def is_public() -> ColumnElement[bool]:
    """Tell which recipes everyone may see. Every public query must use it."""
    return and_(Recipe.published_version_id.is_not(None), Recipe.retracted_at.is_(None))


def summarize(slug: str, version: RecipeVersion) -> RecipeSummary:
    """Return what the lists show of a recipe."""
    fields = {name: getattr(version, name) for name in RecipeSummary.model_fields if name != "slug"}
    return RecipeSummary.model_validate(fields | {"slug": slug})


def find_public(db: Session, slug: str) -> tuple[Recipe, RecipeVersion]:
    """Return a published recipe. A hidden one looks as if it did not exist."""
    row = db.execute(
        select(Recipe, RecipeVersion)
        .join(Recipe, Recipe.published_version_id == RecipeVersion.id)
        .where(Recipe.slug == slug, is_public())
    ).one_or_none()
    if row is None:
        raise ApiError(404, "not_found", "This recipe does not exist.")
    recipe, version = row
    return recipe, version


def get_recipe(db: Session, slug: str) -> RecipeDetail:
    """Return a published recipe as its page shows it."""
    return describe_version(db, *find_public(db, slug))


def describe_version(db: Session, recipe: Recipe, version: RecipeVersion) -> RecipeDetail:
    """Return one version as its page shows it. The caller has checked who may see it."""
    values = {
        name: getattr(version, name)
        for name in RecipeDetail.model_fields
        if name not in ("slug", "author", "adapted_from")
    }
    values |= {
        "slug": recipe.slug,
        "author": find_author(db, recipe.owner_id),
        "adapted_from": find_parent(db, version.parent_version_id),
    }
    return RecipeDetail.model_validate(values)


def find_parent(db: Session, version_id: UUID | None) -> ParentRecipe | None:
    """Return the public recipe that a version adapts."""
    if version_id is None:
        return None
    row = db.execute(
        select(Recipe.slug, RecipeVersion.title)
        .join(RecipeVersion, RecipeVersion.recipe_id == Recipe.id)
        .where(RecipeVersion.id == version_id, is_public())
    ).one_or_none()
    return ParentRecipe(slug=row.slug, title=row.title) if row else None


def find_author(db: Session, owner_id: UUID | None) -> AuthorName | None:
    """Return the public name of a cook. A closed account has none."""
    if owner_id is None:
        return None
    profile = db.scalar(
        select(Profile)
        .join(User, User.id == Profile.user_id)
        .where(User.id == owner_id, User.status == "active")
    )
    return AuthorName.model_validate(profile) if profile else None
