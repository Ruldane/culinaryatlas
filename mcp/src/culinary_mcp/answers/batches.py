"""What the tools of one cooking for several meals answer."""

from datetime import date
from typing import Literal

from pydantic import BaseModel, Field

from culinary_mcp.schemas import RecipeSummary


class BatchDish(BaseModel):
    """A dish to cook in one go."""

    recipe: RecipeSummary
    servings: int = Field(description="Of all its meals together.")
    fridge_days: int = Field(description="After that many days, the portion must be frozen.")
    notes: list[Literal["rice", "fish", "crisp", "freezer"]] = Field(
        description="Rice and fish wait one day only. Crisp and freezer: the texture suffers."
    )


class BatchMeal(BaseModel):
    """One of the meals."""

    slug: str
    title: str
    day: date
    kept: Literal["fridge", "freezer"] | None = Field(description="Null: eaten when cooked.")


class BatchPlan(BaseModel):
    """What the week would look like. Nothing is planned yet."""

    dishes: list[BatchDish]
    meals: list[BatchMeal]
