"""Public catalog."""

from fastapi import APIRouter

from app.api.v1.dependencies import Db
from app.modules.catalog import reading
from app.modules.catalog.schemas import RecipeDetail

router = APIRouter(tags=["catalog"])


@router.get("/recipes/{slug}", operation_id="getRecipe")
def get_recipe(slug: str, db: Db) -> RecipeDetail:
    """Return a published recipe, with its origin and its credits."""
    return reading.get_recipe(db, slug)
