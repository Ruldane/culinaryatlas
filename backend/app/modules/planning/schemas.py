"""What the endpoints of the plan and of the shopping lists receive and return."""

from datetime import date, datetime, timedelta
from typing import Annotated, Self
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

from app.modules.catalog.content import Quantity as NewQuantity
from app.modules.catalog.content import Unit
from app.modules.catalog.keeping import Kept
from app.modules.catalog.schemas import Quantity, RecipeSummary
from app.modules.household.schemas import Measured
from app.modules.planning.models import AtHome, Slot

LONGEST_DAYS = 35
ListName = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=80, pattern=r"^[^\x00]*$"),
]
ItemName = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=200, pattern=r"^[^\x00]*$"),
]
Servings = Annotated[int, Field(ge=1, le=100)]


class _Input(BaseModel):
    model_config = ConfigDict(extra="forbid")


class _Output(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class Period(_Input):
    """Days of the plan, both ends included."""

    start: date
    end: date

    @model_validator(mode="after")
    def check_length(self) -> Self:
        """Refuse what would read a whole life."""
        if not timedelta(0) <= self.end - self.start < timedelta(days=LONGEST_DAYS):
            raise ValueError("the period must have 1 to 35 days")
        return self


class NewMeal(_Input):
    """A recipe to cook. Without `servings`, the size of the household is used."""

    slug: Annotated[str, Field(max_length=200)]
    day: date
    slot: Slot
    servings: Servings | None = None


class MealChange(_Input):
    """The fields to change. Those left out stay as they are."""

    day: date = date.min
    slot: Slot = Slot.DINNER
    servings: Servings = 1


class MealBatch(BaseModel):
    """The cooking that a meal comes from, when it was cooked for several."""

    id: UUID
    cooked_on: date
    kept: Kept | None = Field(description="Where it waits. Null: eaten when it is cooked.")
    cooks: int = Field(description="Servings of this dish in the whole cooking.")


class Meal(BaseModel):
    """A recipe on a day. Its recipe is null when it is no longer public."""

    id: UUID
    day: date
    slot: Slot
    servings: int | None = Field(description="Null: the recipe does not say how many it serves.")
    recipe: RecipeSummary | None
    batch: MealBatch | None = None


class MealPlan(BaseModel):
    """The meals of a period, in order."""

    items: list[Meal]


class PlanToBuy(Period):
    """Turn the meals of a period into a list."""

    name: ListName | None = None
    use_pantry: bool = True


class NewList(_Input):
    """An empty list, or a new name."""

    name: ListName


class NewItem(Measured):
    """A line to add by hand."""

    name: ItemName


class ItemChange(_Input):
    """The fields to change. Those left out stay as they are."""

    name: ItemName = ""
    quantity: NewQuantity | None = None
    unit: Unit | None = None
    bought: bool = False
    # Only "to buy after all".
    at_home: None = None


class Item(_Output):
    """One line of a list."""

    id: UUID
    name: str
    quantity: Quantity | None
    unit: str | None
    sources: list[str] = Field(description="Recipes that ask for it.")
    at_home: AtHome | None = Field(description="Probably there already: to check, not to buy.")
    bought: bool


class ListSummary(_Output):
    """A list among the others."""

    id: UUID
    name: str
    created_at: datetime
    left: int
    bought: int


class ListOfLists(BaseModel):
    """The lists of a person, the latest first."""

    items: list[ListSummary]


class Shopping(_Output):
    """A list with its lines."""

    id: UUID
    name: str
    created_at: datetime
    items: list[Item]
