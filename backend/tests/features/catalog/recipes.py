from collections.abc import Callable
from typing import Any

import pytest
from sqlalchemy.orm import Session

from app.modules.catalog.content import RecipeContent
from app.modules.catalog.models import Origin, Recipe
from app.modules.catalog.publication import add_version, create_recipe, publish

TAGINE: dict[str, Any] = {
    "title": "Chicken tagine",
    "description": "Slow cooked with preserved lemon.",
    "servings": 4,
    "prep_minutes": 20,
    "cook_minutes": 60,
    "total_minutes": 80,
    "difficulty": "easy",
    "course": "main",
    "countries": ["MA"],
    "terms": [{"kind": "specialty", "name": "Tagine", "country": "MA"}],
    "ingredients": [
        {"name": "chicken thighs", "ingredient": "Chicken", "quantity": "1.2", "unit": "kg"},
        {"name": "preserved lemon", "ingredient": "Lemon", "quantity": "0.5"},
        {"name": "salt", "ingredient": "Salt", "note": "to taste", "text": "Salt, to taste"},
    ],
    "steps": [
        {"instruction": "Brown the chicken."},
        {"instruction": "Cover and simmer.", "duration_seconds": 3600},
    ],
}

AddRecipe = Callable[..., Recipe]


@pytest.fixture
def add_recipe(db: Session) -> AddRecipe:
    """Create and publish a recipe. Named values replace those of the tagine."""

    def add(origin: Origin = Origin.USER, published: bool = True, **changes: object) -> Recipe:
        content = RecipeContent.model_validate(TAGINE | changes)
        recipe = create_recipe(db, content.title, owner_id=None)
        version = add_version(db, recipe, content, origin)
        if published:
            publish(db, recipe, version)
        db.commit()
        return recipe

    return add
