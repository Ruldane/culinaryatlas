"""Find what can be cooked with what is in the kitchen. No AI: only the checked lists."""

from collections.abc import Iterable
from dataclasses import dataclass, field
from typing import Any

from pydantic import BaseModel
from sqlalchemy import ColumnElement, Text, and_, any_, cast, func, not_, select
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Session, selectinload

from app.modules.catalog.foods import FoodGroup, is_staple, read_foods, same_food, words_of
from app.modules.catalog.models import Recipe, RecipeSearch, RecipeVersion
from app.modules.catalog.reading import is_public, summarize
from app.modules.catalog.schemas import RecipeSummary

# The lines of this many recipes are read, to rank them well.
CANDIDATES = 60


@dataclass(frozen=True)
class LeftOut:
    """What must not be in the dish. No search and no answer may set it aside."""

    groups: frozenset[FoodGroup] = frozenset()
    foods: frozenset[str] = field(default_factory=frozenset)

    def __or__(self, other: "LeftOut") -> "LeftOut":
        """Leave out what either of the two leaves out."""
        return LeftOut(self.groups | other.groups, self.foods | other.foods)

    def found_in(self, line: str) -> list[str]:
        """Return what a line holds although it must not."""
        reading, words = read_foods(line), set(words_of(line))
        groups = [str(group) for group in sorted(self.groups & reading.groups)]
        return groups + [
            food
            for food in sorted(self.foods)
            if set(read_foods(food).foods) & set(reading.foods) or set(words_of(food)) <= words
        ]


class Match(BaseModel):
    """A recipe, with what the person has and what is missing."""

    recipe: RecipeSummary
    have: list[str]
    missing: list[str]
    staples: list[str]
    unchecked: list[str]


def _array(values: Any) -> Any:  # noqa: ANN401
    return cast(sorted(values), ARRAY(Text))


def allows(left_out: LeftOut) -> ColumnElement[bool]:
    """Tell which recipes hold nothing that must be left out, as far as the lists know."""
    rules = [not_(RecipeSearch.groups.bool_op("&&")(_array(left_out.groups)))]
    for food in left_out.foods:
        rules.append(not_(RecipeSearch.foods.bool_op("&&")(_array(read_foods(food).foods))))
        rules.append(not_(RecipeSearch.words.bool_op("@>")(_array(words_of(food)))))
    return and_(*rules)


class Kitchen:
    """What is at hand, ready to be compared with many lines."""

    def __init__(self, have: Iterable[str]) -> None:
        self._items: dict[str, set[tuple[str, ...]]] = {}
        for item in have:
            foods = read_foods(item).foods
            for food in foods:
                self._items.setdefault(food, set()).add(foods)

    def has(self, line: str) -> bool:
        """Tell whether the kitchen has what this line asks for."""
        wanted = read_foods(line).foods
        return any(same_food(item, wanted) for food in wanted for item in self._items.get(food, ()))


def compare(kitchen: Kitchen, slug: str, version: RecipeVersion) -> Match:
    """Sort the lines of a recipe: at hand, missing, or in every kitchen."""
    match = Match(
        recipe=summarize(slug, version),
        have=[],
        missing=[],
        staples=[],
        unchecked=unchecked(version),
    )
    for line in version.ingredients:
        if kitchen.has(line.text):
            match.have.append(line.name)
        elif is_staple(read_foods(line.text).foods):
            match.staples.append(line.name)
        else:
            match.missing.append(line.name)
    return match


def unchecked(version: RecipeVersion) -> list[str]:
    """Return the lines that nobody can vouch for."""
    return [line.name for line in version.ingredients if not read_foods(line.text).checked]


def _share(foods: Any) -> Any:  # noqa: ANN401
    """Say how much of a recipe is at hand, as the database can tell without reading lines."""
    food = func.unnest(RecipeSearch.foods).column_valued("food")
    shared = select(func.count()).where(food == any_(foods)).correlate(RecipeSearch)
    return shared.scalar_subquery() * 1.0 / func.cardinality(RecipeSearch.foods)


def find_candidates(
    db: Session,
    using: list[str],
    have: list[str],
    left_out: LeftOut,
    *,
    max_time: int | None = None,
    limit: int | None = None,
) -> list[tuple[str, RecipeVersion]]:
    """Return recipes that use some foods, those that need the least beside them first."""
    foods = _array({food for item in using for food in read_foods(item).foods})
    at_hand = _array({food for item in have for food in read_foods(item).foods})
    query = (
        select(Recipe.slug, RecipeVersion)
        .join(RecipeVersion, RecipeVersion.id == Recipe.published_version_id)
        .join(RecipeSearch, RecipeSearch.recipe_id == Recipe.id)
        .where(is_public(), allows(left_out), RecipeSearch.foods.bool_op("&&")(foods))
        .order_by(_share(at_hand).desc(), Recipe.published_at.desc())
        .limit(limit or CANDIDATES)
        .options(
            selectinload(RecipeVersion.countries),
            selectinload(RecipeVersion.photo),
            selectinload(RecipeVersion.ingredients),
        )
    )
    if max_time:
        query = query.where(RecipeVersion.total_minutes <= max_time)
    return [(slug, version) for slug, version in db.execute(query)]


def find_matches(
    db: Session, have: list[str], left_out: LeftOut, max_time: int | None, limit: int
) -> list[Match]:
    """Return the recipes that use the most of what is there and ask for the least."""
    kitchen = Kitchen(have)
    found = find_candidates(db, have, have, left_out, max_time=max_time)
    matches = [compare(kitchen, slug, version) for slug, version in found]
    # Stable: between two equal matches, the newest recipe comes first.
    matches.sort(key=lambda match: (-_coverage(match), len(match.missing)))
    return [match for match in matches if match.have][:limit]


def _coverage(match: Match) -> float:
    return len(match.have) / (len(match.have) + len(match.missing))
