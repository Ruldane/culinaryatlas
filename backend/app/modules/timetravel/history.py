"""When a food reached a part of the world, with the source that says it.

Silence is an answer too: a food without a line for a region is "not known", never "always there".
"""

from functools import cache
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

FIRST_YEAR, LAST_YEAR = 1000, 2000
Year = Annotated[int, Field(ge=FIRST_YEAR, le=LAST_YEAR)]


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Source(_Strict):
    """Where a date comes from."""

    title: str
    publisher: str
    url: Annotated[str, Field(pattern="^https://")]


class Region(_Strict):
    """Countries that a food reached at about the same time."""

    name: str
    countries: list[str]


class Arrival(_Strict):
    """A food that reaches a region."""

    region: str
    year: Year
    precision: Literal["year", "decade", "century"]
    note: str
    source: str


class FoodHistory(_Strict):
    """Where a food was before the year 1000, and where it went."""

    food: str
    name: str
    home: list[str]
    arrivals: list[Arrival]


class History(_Strict):
    """The whole file."""

    regions: dict[str, Region]
    sources: dict[str, Source]
    foods: list[FoodHistory]


@cache
def load_history() -> History:
    """Read the file once."""
    text = Path(__file__).with_name("arrivals.json").read_text(encoding="utf-8")
    return History.model_validate_json(text)


@cache
def region_of(country: str) -> str | None:
    """Return the region of a country."""
    regions = load_history().regions.items()
    return next((key for key, region in regions if country in region.countries), None)


@cache
def _by_food() -> dict[tuple[str, str], Arrival]:
    return {
        (food.food, arrival.region): arrival
        for food in load_history().foods
        for arrival in food.arrivals
    }


@cache
def _names() -> dict[str, str]:
    return {food.food: food.name for food in load_history().foods}


def name_of(food: str) -> str:
    """Return the name of a food that the file knows."""
    return _names()[food]


def find_arrival(food: str, country: str) -> Arrival | None:
    """Return when a food reached a country, if a source says it."""
    region = region_of(country)
    return _by_food().get((food, region)) if region else None


def is_known(food: str, country: str) -> bool:
    """Tell whether the file says anything about a food in a country."""
    region = region_of(country)
    home = any(one.food == food and region in one.home for one in load_history().foods)
    return home or find_arrival(food, country) is not None
