"""Find dishes that everyone at the table can eat. Nothing about the guests is stored."""

from collections.abc import Sequence
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.modules.catalog.foods import FoodGroup
from app.modules.catalog.matching import CANDIDATES, LeftOut, allows, unchecked
from app.modules.catalog.models import Recipe, RecipeSearch, RecipeVersion
from app.modules.catalog.reading import is_public, summarize
from app.modules.catalog.schemas import RecipeSummary
from app.modules.household.schemas import Foods, Groups

SUITS = 12
ALMOST = 6


class Guest(BaseModel):
    """What one guest does not eat. No name: the page keeps it."""

    model_config = ConfigDict(extra="forbid")

    groups: Groups = []
    foods: Foods = []


class Table(BaseModel):
    """The guests, in the order of the page."""

    model_config = ConfigDict(extra="forbid")

    guests: Annotated[list[Guest], Field(min_length=1, max_length=20)]
    max_time: Annotated[int, Field(gt=0, le=100_000)] | None = None


class Conflict(BaseModel):
    """Why one guest cannot eat a dish as it is."""

    guest: int = Field(description="Place of the guest in the request, from 0.")
    lines: list[str]


class TableDish(BaseModel):
    """A dish for the table."""

    recipe: RecipeSummary
    unchecked: list[str] = Field(description="Ingredients to read on their label.")
    conflicts: list[Conflict]


class TableAnswer(BaseModel):
    """Dishes for everyone, then those where a single ingredient is in the way."""

    suits: list[TableDish]
    almost: list[TableDish]
    left_out_groups: list[FoodGroup]
    left_out_foods: list[str]


def set_table(db: Session, table: Table) -> TableAnswer:
    """Look for dishes that suit everyone, and for those that one change would open."""
    guests = [LeftOut(frozenset(guest.groups), frozenset(guest.foods)) for guest in table.guests]
    everyone = LeftOut()
    for guest in guests:
        everyone |= guest
    suits = [_describe(slug, version, guests) for slug, version in _read(db, table, everyone)]
    others = [_describe(slug, version, guests) for slug, version in _read(db, table, LeftOut())]
    almost = [dish for dish in others if len(_lines(dish)) == 1]
    return TableAnswer(
        # The lines are read again here: the index only narrows the search.
        suits=[dish for dish in suits if not dish.conflicts][:SUITS],
        almost=almost[:ALMOST],
        left_out_groups=sorted(everyone.groups),
        left_out_foods=sorted(everyone.foods),
    )


def _lines(dish: TableDish) -> set[str]:
    return {line for conflict in dish.conflicts for line in conflict.lines}


def _read(db: Session, table: Table, left_out: LeftOut) -> Sequence[tuple[str, RecipeVersion]]:
    query = (
        select(Recipe.slug, RecipeVersion)
        .join(RecipeVersion, RecipeVersion.id == Recipe.published_version_id)
        .join(RecipeSearch, RecipeSearch.recipe_id == Recipe.id)
        .where(is_public(), allows(left_out))
        .order_by(Recipe.published_at.desc(), Recipe.id.desc())
        .limit(CANDIDATES)
        .options(
            selectinload(RecipeVersion.countries),
            selectinload(RecipeVersion.photo),
            selectinload(RecipeVersion.ingredients),
        )
    )
    if table.max_time:
        query = query.where(RecipeVersion.total_minutes <= table.max_time)
    # What can be vouched for comes first. Stable: then the newest.
    rows = [(slug, version) for slug, version in db.execute(query)]
    return sorted(rows, key=lambda row: len(unchecked(row[1])))


def _describe(slug: str, version: RecipeVersion, guests: Sequence[LeftOut]) -> TableDish:
    conflicts = []
    for place, guest in enumerate(guests):
        lines = [line.name for line in version.ingredients if guest.found_in(line.text)]
        if lines:
            conflicts.append(Conflict(guest=place, lines=lines))
    return TableDish(
        recipe=summarize(slug, version), unchecked=unchecked(version), conflicts=conflicts
    )
