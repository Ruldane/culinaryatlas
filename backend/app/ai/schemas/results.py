"""What a run stores. The visibility of the recipes is checked again at each reading."""

from enum import StrEnum
from typing import Literal
from uuid import UUID

from pydantic import BaseModel

from app.modules.catalog.foods import FoodGroup
from app.modules.studio.content import DraftContent


class Note(StrEnum):
    """Warnings of the site. They come from fixed rules, never from the model."""

    POULTRY = "poultry"
    GROUND_MEAT = "ground_meat"
    WHOLE_MEAT = "whole_meat"
    FISH = "fish"
    EGGS = "eggs"
    APPLIANCE = "appliance"
    ALLERGENS = "allergens"
    VULNERABLE = "vulnerable"
    HEALTH = "health"


class Suggestion(BaseModel):
    """A recipe of the atlas, and why it fits when a model said it."""

    recipe_id: UUID
    why: str = ""


class RunResult(BaseModel):
    """The checked result of a run."""

    kind: Literal["recipes", "recipe", "question", "nothing", "declined"]
    # Who chose and wrote it. "site": only the search, without a model.
    written_by: Literal["ai", "site"]
    # Why the site answered alone, when a model was expected.
    fallback: str | None = None
    message: str = ""
    suggestions: list[Suggestion] = []
    # False when the recipes are only neighbors of what was asked.
    enough: bool = True
    recipe: DraftContent | None = None
    changes: list[str] = []
    notes: list[Note] = []
    ingredients: list[str] = []
    left_out_groups: list[FoodGroup] = []
    left_out_foods: list[str] = []
    max_minutes: int | None = None
