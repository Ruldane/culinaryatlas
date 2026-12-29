"""What the household endpoints receive and return."""

from datetime import date
from typing import Annotated, Self
from uuid import UUID

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    model_validator,
)

from app.modules.catalog.content import Quantity as NewQuantity
from app.modules.catalog.content import Unit
from app.modules.catalog.foods import FoodGroup
from app.modules.catalog.schemas import Quantity
from app.modules.household.models import Appliance

FoodName = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=60, pattern=r"^[^\x00]*$"),
]


def _unique[T](values: list[T]) -> list[T]:
    return list(dict.fromkeys(values))


Groups = Annotated[list[FoodGroup], Field(max_length=len(FoodGroup)), AfterValidator(_unique)]
Foods = Annotated[list[FoodName], Field(max_length=30), AfterValidator(_unique)]
Appliances = Annotated[list[Appliance], Field(max_length=len(Appliance)), AfterValidator(_unique)]


class Preferences(BaseModel):
    """What the person confirmed. An empty list of appliances means that nothing was said."""

    model_config = ConfigDict(from_attributes=True)

    household_size: int | None
    excluded_groups: list[FoodGroup]
    excluded_foods: list[str]
    appliances: list[Appliance]
    personal_suggestions: bool = Field(
        description="True: what the person keeps, likes and follows may choose suggestions."
    )


NOTHING_SAID = Preferences(
    household_size=None,
    excluded_groups=[],
    excluded_foods=[],
    appliances=[],
    personal_suggestions=False,
)


class PreferencesChange(BaseModel):
    """The fields to change. Those left out stay as they are."""

    model_config = ConfigDict(extra="forbid")

    household_size: Annotated[int, Field(ge=1, le=20)] | None = None
    excluded_groups: Groups = []
    excluded_foods: Foods = []
    appliances: Appliances = []
    personal_suggestions: bool = False


class Measured(BaseModel):
    """How much there is. A unit means nothing without a quantity."""

    model_config = ConfigDict(extra="forbid")

    quantity: NewQuantity | None = None
    unit: Unit | None = None

    @model_validator(mode="after")
    def check_unit(self) -> Self:
        """Refuse "kg of rice" without a number."""
        if self.unit and self.quantity is None:
            raise ValueError("a unit needs a quantity")
        return self


class NewPantryItem(Measured):
    """Something at home. The date is the one that the person read on it."""

    name: FoodName
    expires_on: date | None = None
    frozen: Annotated[bool, Field(description="It is in the freezer.")] = False


class NewPantryItems(BaseModel):
    """Things to add at once. What is there already grows."""

    model_config = ConfigDict(extra="forbid")

    items: Annotated[list[NewPantryItem], Field(min_length=1, max_length=50)]


class PantryChange(BaseModel):
    """The fields to change. Those left out stay as they are."""

    model_config = ConfigDict(extra="forbid")

    name: FoodName = ""
    quantity: NewQuantity | None = None
    unit: Unit | None = None
    expires_on: date | None = None
    frozen: bool = False


class PantryEntry(BaseModel):
    """Something at home."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    quantity: Quantity | None
    unit: str | None
    expires_on: date | None
    frozen: bool


class Pantry(BaseModel):
    """What is at home, what must be used first at the top."""

    items: list[PantryEntry]
    reads_photos: bool = Field(description="True: a model may read a photo for this person.")
