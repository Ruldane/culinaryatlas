"""Keep the words of each published recipe ready to be searched."""

from uuid import UUID

from sqlalchemy import text
from sqlalchemy.orm import Session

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
