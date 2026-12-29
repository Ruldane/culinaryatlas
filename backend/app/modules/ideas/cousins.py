"""Dishes of other countries that are made of nearly the same things."""

from math import log

from pydantic import BaseModel
from sqlalchemy import Text, cast, func, select
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Session, selectinload

from app.core.errors import ApiError
from app.modules.catalog.foods import STAPLES
from app.modules.catalog.models import Recipe, RecipeSearch, RecipeVersion
from app.modules.catalog.reading import is_public, summarize
from app.modules.catalog.schemas import RecipeSummary

SHOWN = 4
READ = 80
# With less than this in common, two dishes only share a kitchen.
CLOSE = 0.18


class Cousin(BaseModel):
    """A close dish from elsewhere, and what the two share."""

    recipe: RecipeSummary
    shared: list[str]


class Cousins(BaseModel):
    """The closest first, one for each country."""

    items: list[Cousin]


def find_cousins(db: Session, slug: str) -> Cousins:
    """Compare the foods. A rare one says more than an onion."""
    row = db.execute(
        select(Recipe.id, RecipeVersion, RecipeSearch.foods)
        .join(RecipeVersion, RecipeVersion.id == Recipe.published_version_id)
        .join(RecipeSearch, RecipeSearch.recipe_id == Recipe.id)
        .where(Recipe.slug == slug, is_public())
    ).one_or_none()
    if row is None:
        raise ApiError(404, "not_found", "This recipe does not exist.")
    recipe_id, version, foods = row
    mine = set(foods) - STAPLES
    homes = {country.code for country in version.countries}
    if not mine or not homes:
        return Cousins(items=[])
    weights = _weigh(db)
    rows = db.execute(
        select(Recipe.slug, RecipeVersion, RecipeSearch.foods)
        .join(RecipeVersion, RecipeVersion.id == Recipe.published_version_id)
        .join(RecipeSearch, RecipeSearch.recipe_id == Recipe.id)
        .where(
            is_public(),
            Recipe.id != recipe_id,
            RecipeSearch.foods.bool_op("&&")(cast(sorted(mine), ARRAY(Text))),
        )
        .order_by(_common(mine).desc(), Recipe.id)
        .limit(READ)
        .options(selectinload(RecipeVersion.countries), selectinload(RecipeVersion.photo))
    )
    scored = []
    for other_slug, other, other_foods in rows:
        theirs = set(other_foods) - STAPLES
        shared = mine & theirs
        score = _sum(shared, weights) / _sum(mine | theirs, weights)
        if score >= CLOSE and not homes & {country.code for country in other.countries}:
            scored.append((score, other_slug, other, shared))
    items: list[Cousin] = []
    seen: set[str] = set()
    for _, other_slug, other, shared in sorted(scored, key=lambda one: (-one[0], one[1])):
        codes = {country.code for country in other.countries}
        if codes and not codes & seen and len(items) < SHOWN:
            seen |= codes
            names = sorted(shared, key=lambda food: (-weights[food], food))
            items.append(Cousin(recipe=summarize(other_slug, other), shared=names[:5]))
    return Cousins(items=items)


def _common(foods: set[str]):  # type: ignore[no-untyped-def]  # noqa: ANN202
    food = func.unnest(RecipeSearch.foods).column_valued("food")
    count = select(func.count()).where(food.in_(sorted(foods))).correlate(RecipeSearch)
    return count.scalar_subquery()


def _weigh(db: Session) -> dict[str, float]:
    """Say how much each food tells about a dish."""
    foods = (
        select(func.unnest(RecipeSearch.foods).label("food"))
        .join(Recipe, Recipe.id == RecipeSearch.recipe_id)
        .where(is_public())
        .subquery()
    )
    rows = db.execute(select(foods.c.food, func.count()).group_by(foods.c.food)).all()
    total = db.scalar(select(func.count()).select_from(Recipe).where(is_public())) or 1
    return {name: log(1 + total / count) for name, count in rows}


def _sum(foods: set[str], weights: dict[str, float]) -> float:
    return sum(weights[food] for food in foods)
