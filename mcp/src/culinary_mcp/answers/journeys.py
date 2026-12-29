"""Around the world in 80 dinners."""

from datetime import date

from pydantic import BaseModel, Field

from culinary_mcp.schemas import CountryName, RecipeSummary


class Dinner(BaseModel):
    """What was cooked at a stop."""

    title: str
    cooked_on: date


class Stop(CountryName):
    """A country of the road."""

    place: int
    dinner: Dinner | None


class Journey(BaseModel):
    """Where the person is. The stops can be cooked in any order."""

    started_on: date
    cooked: int
    finished_on: date | None
    stops: list[Stop]
    next: Stop | None = Field(description="The first stop of the road without a dinner.")
    recipes: list[RecipeSummary] = Field(description="Some dishes for the next stop.")


class JourneyPage(BaseModel):
    """The journey, or how many stops a new one would have."""

    journey: Journey | None = Field(description="Null when no journey has started.")
    ready: int = Field(description="The stops of a journey that would start now.")
