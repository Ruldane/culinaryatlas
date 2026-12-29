"""Help of a model with a dish that goes wrong, or a recipe that someone tells."""

from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

from culinary_mcp.schemas import NOTES


class _Noted(BaseModel):
    notes: list[str] = Field(description="Safety notes. Always show them to the person.")

    @field_validator("notes")
    @classmethod
    def explain_notes(cls, notes: list[str]) -> list[str]:
        """Replace the codes of the API by sentences."""
        return [NOTES.get(note, note) for note in notes]


class ToldIngredient(BaseModel):
    """One line. What the person did not say is empty."""

    quantity: str
    unit: str | None
    name: str
    note: str


class ToldStep(BaseModel):
    """One step."""

    instruction: str
    duration_seconds: int | None


class ToldText(BaseModel):
    """The recipe in order. What the person did not say is empty or null."""

    title: str
    description: str
    servings: int | None
    total_minutes: int | None
    ingredients: list[ToldIngredient]
    steps: list[ToldStep]


class ToldRecipe(_Noted):
    """A recipe of the person, and what to check with them."""

    recipe: ToldText
    doubts: list[str] = Field(description="Ask them to the person. Never fill them in.")


class Rescue(_Noted):
    """What to do now."""

    throw_away: bool = Field(description="True: say it first. The food is not safe to eat.")
    message: str
    now: list[str]
    next_time: str


class KitchenHelp(BaseModel):
    """A request being answered. Ask again until its status is final."""

    id: UUID
    status: Literal["queued", "running", "succeeded", "failed"]
    error: str | None
    kept: ToldRecipe | None
    rescue: Rescue | None


class SavedDraft(BaseModel):
    """A private draft. The person finishes it on the site, under My recipes."""

    recipe_id: UUID
