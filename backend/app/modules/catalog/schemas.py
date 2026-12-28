"""What the catalog endpoints return."""

from datetime import datetime
from decimal import Decimal
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, PlainSerializer

from app.modules.catalog.content import Difficulty

# "1.5", never "1.500" and never a binary float.
Quantity = Annotated[Decimal, PlainSerializer(lambda value: f"{value.normalize():f}", str)]


class _Output(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class CountryName(_Output):
    """A country."""

    code: str
    name: str


class TermLink(_Output):
    """A cuisine, a region or a specialty."""

    kind: Literal["cuisine", "region", "specialty"]
    slug: str
    name: str


class IngredientItem(_Output):
    """One line of the list. Without a quantity, show `text` and never scale it."""

    section: str | None
    quantity: Quantity | None
    quantity_max: Quantity | None
    unit: str | None
    name: str
    note: str | None
    text: str


class StepItem(_Output):
    """One step of the method."""

    instruction: str
    duration_seconds: int | None


class SourceCredit(_Output):
    """Credits of an imported recipe."""

    title: str
    url: str
    attribution: str
    license: str
    license_url: str
    revision: str | None
    retrieved_at: datetime
    changes: str | None


class RecipeSummary(_Output):
    """A recipe in a list."""

    slug: str
    title: str
    description: str
    total_minutes: int | None
    difficulty: Difficulty | None
    origin: Literal["user", "imported", "ai"]
    countries: list[CountryName]


class RecipeDetail(RecipeSummary):
    """A whole recipe. What is unknown is null."""

    servings: int | None
    prep_minutes: int | None
    cook_minutes: int | None
    terms: list[TermLink]
    ingredients: list[IngredientItem]
    steps: list[StepItem]
    source: SourceCredit | None
