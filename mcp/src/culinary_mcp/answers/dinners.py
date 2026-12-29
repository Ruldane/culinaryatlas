"""Dinners of two distant kitchens."""

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field, ValidationInfo, model_validator

from culinary_mcp.answers.links import LINK, write_link
from culinary_mcp.schemas import RecipeSummary


class Seat(BaseModel):
    """One of the two kitchens."""

    name: str | None
    joined: bool
    steps_done: int
    seated: bool = Field(description="True: they are at the table.")


class TimedStep(BaseModel):
    """One step, placed backward from the meal."""

    instruction: str
    starts_before: int = Field(description="Seconds between its start and the meal.")
    seconds: int
    estimated: bool = Field(description="True: the recipe gives no time for this step.")


class Room(BaseModel):
    """The dinner, as both kitchens see it."""

    id: UUID
    recipe: RecipeSummary
    serve_at: datetime
    now: datetime
    seconds: int = Field(description="Seconds between the first step and the meal.")
    steps: list[TimedStep]
    host: Seat
    guest: Seat


class PlannedDinner(BaseModel):
    """A dinner in the list."""

    id: UUID
    recipe: RecipeSummary
    serve_at: datetime
    guest_name: str | None
    guest_joined: bool


class PlannedDinners(BaseModel):
    """The dinners of the person, the latest first."""

    items: list[PlannedDinner]


class DinnerCreated(BaseModel):
    """The dinner, and the link for the other kitchen."""

    dinner: Room
    link: str = Field(description=LINK)

    @model_validator(mode="before")
    @classmethod
    def add_link(cls, data: Any, info: ValidationInfo) -> Any:  # noqa: ANN401
        """Build the address that the guest opens."""
        return write_link(data, info, "/together")
