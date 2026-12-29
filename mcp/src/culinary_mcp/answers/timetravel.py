"""What was in the kitchens of the past."""

from pydantic import BaseModel, Field

from culinary_mcp.schemas import CountryName, RecipeSummary


class FoodArrival(BaseModel):
    """A food that came from elsewhere. Cite its source with its date."""

    name: str
    year: int
    precision: str = Field(description="How exact the year is: year, decade or century.")
    note: str
    source_title: str
    source_publisher: str
    source_url: str


class MissingFood(FoodArrival):
    """A food that a country did not have yet."""

    recipe_count: int


class CountryThen(BaseModel):
    """What a country of today could cook in a year, as far as the sources say."""

    country: CountryName
    region: str = Field(description="The dates are those of this part of the world.")
    year: int
    recipe_count: int
    possible_count: int = Field(description="Recipes where no source says that a food is missing.")
    missing: list[MissingFood]
    possible: list[RecipeSummary] = Field(description="Some of them.")
    impossible: list[RecipeSummary] = Field(description="Some of them.")


class RecipePast(BaseModel):
    """A dish in one of its countries."""

    country: CountryName
    region: str = Field(description="The dates are the first records of this part of the world.")
    possible_since: int | None = Field(description="Null: no source names a later food.")
    arrivals: list[FoodArrival]


class RecipeHistory(BaseModel):
    """Where the foods of a dish came from."""

    countries: list[RecipePast]
    not_known: list[str] = Field(description="Foods without a source. Say so, do not guess.")
