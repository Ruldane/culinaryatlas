"""What the endpoints of the journal and of the passport receive and return."""

from datetime import date
from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from app.modules.catalog.schemas import CountryName, RecipeSummary

Words = Annotated[
    str, StringConstraints(strip_whitespace=True, max_length=1000, pattern=r"^[^\x00]*$")
]
Rating = Annotated[int, Field(ge=1, le=5)]


class _Input(BaseModel):
    model_config = ConfigDict(extra="forbid")


class NewCookedMeal(_Input):
    """A recipe that was cooked."""

    slug: Annotated[str, Field(max_length=200)]
    cooked_on: date
    rating: Rating | None = None
    note: Words = ""
    next_time: Words = ""


class CookedMealChange(_Input):
    """The fields to change. Those left out stay as they are."""

    cooked_on: date = date.min
    rating: Rating | None = None
    note: Words = ""
    next_time: Words = ""


class JournalEntry(BaseModel):
    """A dish on a day. Its recipe is null when it is no longer public."""

    id: UUID
    title: str
    cooked_on: date
    rating: int | None
    note: str
    next_time: str
    recipe: RecipeSummary | None


class Journal(BaseModel):
    """One page of the journal, the latest day first."""

    items: list[JournalEntry]
    next_before: UUID | None = Field(description="Send it as `before` to read the next page.")


class Stamp(CountryName):
    """A country that the person has cooked."""

    continent: str
    times: int
    first_on: date
    dishes: list[str]


class ContinentProgress(BaseModel):
    """How much of a continent was cooked, among the countries that have a recipe here."""

    name: str
    cooked: int
    total: int


class Passport(BaseModel):
    """The countries cooked so far, the newest stamp first, and where to go next."""

    stamps: list[Stamp]
    continents: list[ContinentProgress]
    next: list[RecipeSummary]
