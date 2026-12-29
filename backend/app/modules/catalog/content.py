"""The content of a recipe, checked before it is stored, whoever writes it."""

from datetime import datetime
from decimal import Decimal
from typing import Annotated, Literal, Self
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, StringConstraints, model_validator

from app.modules.catalog.models import TermKind

Unit = Literal[
    "g",
    "kg",
    "ml",
    "l",
    "tsp",
    "tbsp",
    "cup",
    "oz",
    "lb",
    "clove",
    "slice",
    "sprig",
    "bunch",
    "can",
]
Difficulty = Literal["easy", "medium", "hard"]
# What kind of dish it is. "main" is a dish that makes the meal.
Course = Literal[
    "breakfast",
    "starter",
    "soup",
    "main",
    "side",
    "bread",
    "dessert",
    "sauce",
    "drink",
]
# What an AI may estimate when a recipe does not say it.
Fact = Literal["servings", "time", "difficulty", "course"]


def _text(maximum: int) -> StringConstraints:
    return StringConstraints(strip_whitespace=True, min_length=1, max_length=maximum)


Line = Annotated[str, _text(200)]
Minutes = Annotated[int, Field(gt=0, le=60 * 24 * 14)]
Quantity = Annotated[Decimal, Field(gt=0, le=100_000, decimal_places=3)]


class _Part(BaseModel):
    model_config = ConfigDict(extra="forbid")


class IngredientLine(_Part):
    """One line of the list. `ingredient` is the common name used to search."""

    name: Line
    ingredient: Line | None = None
    quantity: Quantity | None = None
    quantity_max: Quantity | None = None
    unit: Unit | None = None
    note: Line | None = None
    section: Line | None = None
    text: Annotated[str, _text(300)] | None = None

    @model_validator(mode="after")
    def check_quantity(self) -> Self:
        """A unit or an upper bound means nothing without a quantity."""
        if self.quantity is None and (self.unit or self.quantity_max):
            raise ValueError("a unit needs a quantity")
        if self.quantity and self.quantity_max and self.quantity_max <= self.quantity:
            raise ValueError("the upper quantity must be larger")
        return self

    def full_text(self) -> str:
        """Return the original words, or build them."""
        if self.text:
            return self.text
        quantity = f"{self.quantity} to {self.quantity_max}" if self.quantity_max else self.quantity
        words = [quantity, self.unit, self.name]
        text = " ".join(str(word) for word in words if word is not None)
        return f"{text}, {self.note}" if self.note else text


class Step(_Part):
    """One step of the method."""

    instruction: Annotated[str, _text(2000)]
    duration_seconds: Annotated[int, Field(gt=0, le=60 * 60 * 24)] | None = None


class TermName(_Part):
    """A cuisine, a region or a specialty, created when it is new."""

    kind: TermKind
    name: Annotated[str, _text(80)]
    country: Annotated[str, StringConstraints(pattern=r"^[A-Z]{2}$")] | None = None


class Source(_Part):
    """Credits of an import."""

    title: Line
    url: HttpUrl
    attribution: Line
    license: Line
    license_url: HttpUrl
    revision: Line | None = None
    retrieved_at: datetime
    changes: Annotated[str, _text(500)] | None = None


class Photo(_Part):
    """The photo of the dish. Without a description or without rights, it is refused."""

    media_id: UUID
    alt_text: Line
    rights: Literal["own", "licensed"]
    attribution: Line | None = None
    license: Line | None = None
    license_url: HttpUrl | None = None
    source_url: HttpUrl | None = None

    @model_validator(mode="after")
    def check_credits(self) -> Self:
        """The photo of someone else needs its author and its license."""
        if self.rights == "licensed" and not (
            self.attribution and self.license and self.license_url
        ):
            raise ValueError("a licensed photo needs its author, its license and its address")
        return self


class RecipeContent(_Part):
    """Everything a version holds, except its origin, which the server decides."""

    title: Annotated[str, _text(120)]
    description: Annotated[str, _text(600)]
    servings: Annotated[int, Field(gt=0, le=100)] | None = None
    prep_minutes: Minutes | None = None
    cook_minutes: Minutes | None = None
    total_minutes: Minutes | None = None
    difficulty: Difficulty | None = None
    course: Course | None = None
    countries: Annotated[
        list[Annotated[str, StringConstraints(pattern=r"^[A-Z]{2}$")]], Field(max_length=10)
    ] = []
    terms: Annotated[list[TermName], Field(max_length=10)] = []
    ingredients: Annotated[list[IngredientLine], Field(min_length=1, max_length=80)]
    steps: Annotated[list[Step], Field(min_length=1, max_length=60)]
    photo: Photo | None = None
    source: Source | None = None

    @model_validator(mode="after")
    def check_times(self) -> Self:
        """The total may be longer than its parts, for example to rest, but never shorter."""
        known = max(self.prep_minutes or 0, self.cook_minutes or 0)
        if self.total_minutes is not None and self.total_minutes < known:
            raise ValueError("the total time is shorter than one of its parts")
        return self
