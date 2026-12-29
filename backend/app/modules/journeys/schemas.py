"""What the endpoints of the journey receive and return."""

from datetime import date
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from app.infrastructure.paper import Language
from app.modules.catalog.schemas import CountryName, RecipeSummary
from app.modules.journal.schemas import Rating, Words


class _Input(BaseModel):
    model_config = ConfigDict(extra="forbid")


class NewJourney(_Input):
    """The day of departure, as the calendar of the person says it."""

    started_on: date


class JourneyDinner(_Input):
    """A dinner of the journey. It also goes into the journal."""

    slug: Annotated[str, Field(max_length=200)]
    cooked_on: date
    rating: Rating | None = None
    note: Words = ""


class PrintedNotebook(_Input):
    """How to print it. The names of the countries come in the language of the page."""

    language: Language = "en"
    names: Annotated[
        dict[
            Annotated[str, StringConstraints(pattern="^[A-Z]{2}$")],
            Annotated[str, StringConstraints(min_length=1, max_length=80, pattern=r"^[^\x00]*$")],
        ],
        Field(max_length=300),
    ] = {}


class Dinner(BaseModel):
    """What was cooked at a stop."""

    title: str
    cooked_on: date


class Stop(CountryName):
    """A country of the road."""

    place: int
    dinner: Dinner | None


class JourneyState(BaseModel):
    """Where the person is. The stops can be cooked in any order."""

    started_on: date
    cooked: int
    finished_on: date | None
    stops: list[Stop]
    next: Stop | None = Field(description="The first stop of the road without a dinner.")
    recipes: list[RecipeSummary] = Field(description="Some dishes for the next stop.")


class JourneyPage(BaseModel):
    """The journey, or how many stops a new one would have."""

    journey: JourneyState | None
    ready: int
