"""Keep the words of each published recipe ready to be searched."""

from typing import Any
from uuid import UUID

from sqlalchemy import select, text, update
from sqlalchemy.orm import Session

from app.modules.catalog.foods import read_foods, words_of
from app.modules.catalog.models import Recipe, RecipeIngredient, RecipeSearch
from app.modules.outbox.service import enqueue

# Asks the worker for the vectors of one recipe, or of all of them.
EMBED = "search.embed"

# The title counts most, then what is in the dish and where it is from, then the description.
_INDEX = """
INSERT INTO recipe_search (recipe_id, document, names)
SELECT
    recipes.id,
    setweight(to_tsvector('culinary', version.title), 'A')
        || setweight(to_tsvector('culinary', parts.names), 'B')
        || setweight(to_tsvector('culinary', version.description), 'D'),
    lower(unaccent(version.title || ' ' || parts.names))
FROM recipes
JOIN recipe_versions AS version ON version.id = recipes.published_version_id
CROSS JOIN LATERAL (
    SELECT coalesce(string_agg(name, ' '), '') AS names FROM (
        SELECT name FROM recipe_ingredients WHERE version_id = version.id
        UNION SELECT ingredients.name FROM ingredients
            JOIN recipe_ingredients ON ingredient_id = ingredients.id
            WHERE version_id = version.id
        UNION SELECT terms.name FROM terms
            JOIN recipe_terms ON term_id = terms.id WHERE version_id = version.id
        UNION SELECT countries.name FROM countries
            JOIN recipe_countries ON country_code = countries.code
            WHERE version_id = version.id
    ) AS every_name
) AS parts
WHERE (CAST(:recipe_id AS uuid) IS NULL OR recipes.id = :recipe_id)
ON CONFLICT (recipe_id) DO UPDATE
SET document = excluded.document, names = excluded.names
"""


def index_recipes(db: Session, recipe_id: UUID | None = None) -> None:
    """Index one published recipe, or all of them after a change of the rules above."""
    db.execute(text(_INDEX), {"recipe_id": recipe_id})
    lines = select(RecipeSearch.recipe_id, RecipeIngredient.text).join_from(
        Recipe, RecipeSearch, RecipeSearch.recipe_id == Recipe.id
    )
    lines = lines.join(RecipeIngredient, RecipeIngredient.version_id == Recipe.published_version_id)
    if recipe_id:
        lines = lines.where(Recipe.id == recipe_id)
    texts: dict[UUID, list[str]] = {}
    for owner, line in db.execute(lines):
        texts.setdefault(owner, []).append(line)
    if texts:
        db.execute(update(RecipeSearch), [_read(owner, found) for owner, found in texts.items()])


def ask_for_vectors(db: Session, recipe_id: UUID | None = None) -> None:
    """Let the worker prepare the search by meaning of one recipe, or of all of them."""
    enqueue(db, EMBED, {"recipe_id": str(recipe_id)} if recipe_id else {})


def _read(recipe_id: UUID, lines: list[str]) -> dict[str, Any]:
    readings = [read_foods(line) for line in lines]
    return {
        "recipe_id": recipe_id,
        "foods": sorted({food for reading in readings for food in reading.foods}),
        "words": sorted({word for line in lines for word in words_of(line)}),
        "groups": sorted({group for reading in readings for group in reading.groups}),
    }
