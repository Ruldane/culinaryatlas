"""What the endpoints of a cooking for several days receive and return."""

from datetime import date, timedelta
from typing import Annotated, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.modules.catalog.keeping import KeepNote, Kept
from app.modules.catalog.schemas import RecipeSummary
from app.modules.planning.models import Slot

MOST_DAYS = 28


class NewBatch(BaseModel):
    """One to three dishes cooked on one day, for several meals. The dishes take turns."""

    model_config = ConfigDict(extra="forbid")

    slugs: Annotated[list[Annotated[str, Field(max_length=200)]], Field(min_length=1, max_length=3)]
    cooked_on: date
    slot: Slot = Slot.DINNER
    people: Annotated[int, Field(ge=1, le=12)]
    meals: Annotated[int, Field(ge=2, le=8)] = 4
    days: Annotated[
        list[date] | None, Field(description="One for each meal. Without them, the site chooses.")
    ] = None

    @model_validator(mode="after")
    def _check(self) -> Self:
        if len(set(self.slugs)) != len(self.slugs) or len(self.slugs) > self.meals:
            raise ValueError("each dish once, and one meal at least for each")
        if self.days is None:
            return self
        last = self.cooked_on + timedelta(days=MOST_DAYS)
        if len(set(self.days)) != self.meals or len(self.days) != self.meals:
            raise ValueError("one day for each meal")
        if not all(self.cooked_on <= day <= last for day in self.days):
            raise ValueError("within four weeks after the cooking")
        self.days = sorted(self.days)
        return self


class BatchDish(BaseModel):
    """A dish to cook in one go."""

    recipe: RecipeSummary
    servings: int = Field(description="Of all its meals together.")
    fridge_days: int = Field(description="After that many days, the portion must be frozen.")
    notes: list[KeepNote]


class BatchMeal(BaseModel):
    """One of the meals."""

    slug: str
    title: str
    day: date
    kept: Kept | None = Field(description="Null: eaten on the day it is cooked.")


class BatchPlan(BaseModel):
    """What the week would look like. Nothing is planned yet."""

    dishes: list[BatchDish]
    meals: list[BatchMeal]
