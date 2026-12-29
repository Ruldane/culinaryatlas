"""Choose three dishes for a home that has no idea. No AI."""

from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modules.catalog.matching import allows, find_matches
from app.modules.catalog.models import Recipe, RecipeSearch, RecipeVersion
from app.modules.catalog.reading import is_public
from app.modules.household import pantry
from app.modules.ideas.waste import personal_limits

DISHES = 3
# An evening, not a Sunday.
MINUTES = 75


def choose_dishes(db: Session, user_id: UUID) -> list[UUID]:
    """Take what the pantry allows, then dishes at random. Nothing that the person leaves out."""
    limits = personal_limits(db, user_id)
    have = [item.name for item in pantry.list_items(db, user_id) if not pantry.is_past(item)]
    matches = find_matches(db, have, limits, MINUTES, DISHES) if have else []
    slugs = [match.recipe.slug for match in matches]
    known = {slug: number for number, slug in enumerate(slugs)}
    rows = db.execute(select(Recipe.slug, Recipe.id).where(Recipe.slug.in_(slugs)))
    chosen = [recipe for _, recipe in sorted(rows, key=lambda row: known[row[0]])]
    if len(chosen) < DISHES:
        others = (
            select(Recipe.id)
            .join(RecipeVersion, RecipeVersion.id == Recipe.published_version_id)
            .join(RecipeSearch, RecipeSearch.recipe_id == Recipe.id)
            .where(is_public(), allows(limits), Recipe.id.not_in(chosen))
            # A main dish of a reasonable time first, whatever else after.
            .order_by(
                (RecipeVersion.course == "main").desc().nulls_last(),
                (RecipeVersion.total_minutes <= MINUTES).desc().nulls_last(),
                func.random(),
            )
            .limit(DISHES - len(chosen))
        )
        chosen += db.scalars(others)
    return chosen
