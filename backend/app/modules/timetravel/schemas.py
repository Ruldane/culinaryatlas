"""What the time machine answers."""

from typing import Literal

from pydantic import BaseModel, Field

from app.modules.catalog.schemas import CountryName, RecipeSummary


class FoodArrival(BaseModel):
    """A food that was not always there. Show the source with the date."""

    food: str
    name: str
    year: int
    precision: Literal["year", "decade", "century"]
    note: str
    source_title: str
    source_publisher: str
    source_url: str


class CountryPast(BaseModel):
    """The recipes of a country, for the map."""

    code: str
    recipe_count: int
    waits_until: list[int] = Field(
        description="For each recipe that asks for a later food: the year of the last one."
    )


class WorldPast(BaseModel):
    """Everything the map needs for every year."""

    first_year: int
    last_year: int
    countries: list[CountryPast]


class MissingFood(FoodArrival):
    """A food that a country did not have yet."""

    recipe_count: int = Field(description="Recipes of this country that ask for it.")


class CountryThen(BaseModel):
    """What a country of today could cook in a given year, as far as the sources say."""

    country: CountryName
    region: str
    year: int
    recipe_count: int
    possible_count: int = Field(description="Recipes where no source says that a food is missing.")
    missing: list[MissingFood]
    possible: list[RecipeSummary] = Field(description="Some of them.")
    impossible: list[RecipeSummary] = Field(description="Some of them.")


class RecipePast(BaseModel):
    """A dish of a country, before the foods that came from elsewhere."""

    country: CountryName
    region: str = Field(description="The dates are the first records of this part of the world.")
    possible_since: int | None = Field(description="Null when no source names a later food.")
    arrivals: list[FoodArrival]


class RecipeHistory(BaseModel):
    """One answer for each country of the dish."""

    countries: list[RecipePast]
    not_known: list[str] = Field(description="Foods about which the site has no source here.")
