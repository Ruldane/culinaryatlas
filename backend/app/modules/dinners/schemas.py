"""What the endpoints of the shared dinners receive and return."""

from typing import Annotated, Literal
from uuid import UUID

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, StringConstraints

from app.modules.catalog.schemas import RecipeSummary
from app.modules.ideas.timeline import TimedStep

GuestName = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True, min_length=1, max_length=40, pattern=r"^[^\x00-\x1f<>]*$"
    ),
]


class _Input(BaseModel):
    model_config = ConfigDict(extra="forbid")


class NewDinner(_Input):
    """A dish and the hour when both tables sit down."""

    slug: Annotated[str, Field(max_length=200)]
    serve_at: AwareDatetime


class Move(_Input):
    """Later, or earlier with a negative number."""

    minutes: Annotated[int, Field(ge=-120, le=120)]


class Progress(_Input):
    """What changed in one kitchen. What is left out stays as it is."""

    steps_done: Annotated[int, Field(ge=0, le=200)] | None = None
    seated: bool | None = None


class GuestProgress(Progress):
    """The guest can also say who they are."""

    name: GuestName | None = None


class Seat(BaseModel):
    """One of the two kitchens."""

    name: str | None
    joined: bool
    steps_done: int
    seated: bool


class Room(BaseModel):
    """The dinner, as both kitchens see it."""

    id: UUID
    recipe: RecipeSummary
    serve_at: AwareDatetime
    now: AwareDatetime = Field(description="The clock of the server, the same for both.")
    seconds: int = Field(description="Seconds between the first step and the meal.")
    steps: list[TimedStep]
    host: Seat
    guest: Seat
    mine: Literal["host", "guest"]


class PlannedDinner(BaseModel):
    """A dinner in the list of its host."""

    id: UUID
    recipe: RecipeSummary
    serve_at: AwareDatetime
    guest_name: str | None
    guest_joined: bool


class PlannedDinners(BaseModel):
    """The dinners of a person, the latest first."""

    items: list[PlannedDinner]


class SecretLink(BaseModel):
    """The secret of a link. It is shown once: the site only keeps its hash."""

    secret: str


class DinnerCreated(SecretLink):
    """The dinner, with the secret for the guest."""

    dinner: Room
