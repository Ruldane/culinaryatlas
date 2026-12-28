"""What the household endpoints receive and return."""

from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, StringConstraints

from app.modules.catalog.foods import FoodGroup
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


NOTHING_SAID = Preferences(
    household_size=None, excluded_groups=[], excluded_foods=[], appliances=[]
)


class PreferencesChange(BaseModel):
    """The fields to change. Those left out stay as they are."""

    model_config = ConfigDict(extra="forbid")

    household_size: Annotated[int, Field(ge=1, le=20)] | None = None
    excluded_groups: Groups = []
    excluded_foods: Foods = []
    appliances: Appliances = []
