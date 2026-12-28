"""Sample recipes for development and tests. Written by an AI, labelled as such."""

from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.catalog.content import RecipeContent
from app.modules.catalog.models import Origin, Recipe
from app.modules.catalog.names import slugify
from app.modules.catalog.publication import add_version, create_recipe, publish

FOLDER = Path(__file__).resolve().parents[2] / "samples"


def load_samples(db: Session, app_env: str) -> int:
    """Publish the samples that are not there yet and return how many were added."""
    if app_env == "production":
        raise RuntimeError("sample recipes are not allowed in production")
    added = 0
    for path in sorted(FOLDER.glob("*.json")):
        content = RecipeContent.model_validate_json(path.read_bytes())
        if db.scalar(select(Recipe.id).where(Recipe.slug == slugify(content.title))):
            continue
        recipe = create_recipe(db, content.title, owner_id=None)
        publish(db, recipe, add_version(db, recipe, content, Origin.AI))
        added += 1
    return added
