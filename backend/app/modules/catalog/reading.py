"""Read the published catalog."""

from sqlalchemy import ColumnElement, and_, select
from sqlalchemy.orm import Session

from app.core.errors import ApiError
from app.modules.catalog.models import Recipe, RecipeVersion
from app.modules.catalog.schemas import RecipeDetail


def is_public() -> ColumnElement[bool]:
    """Tell which recipes everyone may see. Every public query must use it."""
    return and_(Recipe.published_version_id.is_not(None), Recipe.retracted_at.is_(None))


def get_recipe(db: Session, slug: str) -> RecipeDetail:
    """Return a published recipe. A hidden one looks as if it did not exist."""
    version = db.scalar(
        select(RecipeVersion)
        .join(Recipe, Recipe.published_version_id == RecipeVersion.id)
        .where(Recipe.slug == slug, is_public())
    )
    if version is None:
        raise ApiError(404, "not_found", "This recipe does not exist.")
    values = {name: getattr(version, name) for name in RecipeDetail.model_fields if name != "slug"}
    return RecipeDetail.model_validate(values | {"slug": slug})
