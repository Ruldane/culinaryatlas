"""Ideas made by rules, without a model."""

from typing import Literal

from pydantic import BaseModel, Field

from culinary_mcp.schemas import RecipeSummary


class Conflict(BaseModel):
    """What a guest cannot eat in a dish."""

    guest: int = Field(description="Place of the guest in the request, from 0.")
    lines: list[str] = Field(description="The ingredients to leave out or replace.")


class TableDish(BaseModel):
    """A dish for the table."""

    recipe: RecipeSummary
    unchecked: list[str] = Field(description="Ingredients to read on their label. Say so.")
    conflicts: list[Conflict]


class TableAnswer(BaseModel):
    """What everyone can eat, then what nearly everyone can."""

    suits: list[TableDish]
    almost: list[TableDish]
    left_out_groups: list[str]
    left_out_foods: list[str]


class TimedStep(BaseModel):
    """A step on the common clock."""

    dish: int = Field(description="Place of its recipe in `recipes`, from 0.")
    step: int
    instruction: str
    starts_before: int = Field(description="Seconds between its start and the meal.")
    seconds: int
    hands: bool = Field(description="False: it cooks or rests by itself.")
    estimated: bool = Field(description="The recipe gives no time: this one is a guess.")


class Timeline(BaseModel):
    """The steps of all the dishes, in the order to do them."""

    recipes: list[RecipeSummary]
    seconds: int
    steps: list[TimedStep]


class Cousin(BaseModel):
    """A close dish of another country."""

    recipe: RecipeSummary
    shared: list[str] = Field(description="The main foods that both have.")


class Cousins(BaseModel):
    """The closest first."""

    items: list[Cousin]


class BasketDish(BaseModel):
    """A recipe of the basket."""

    slug: str
    title: str
    servings: int | None


class BasketLine(BaseModel):
    """One thing to buy."""

    name: str
    quantity: float | None
    unit: str | None
    sources: list[str] = Field(description="The dishes that need it.")
    at_home: Literal["pantry", "staple"] | None = Field(
        description="Probably there already: to check, not to buy."
    )
    aisle: str


class BasketAnswer(BaseModel):
    """What to buy, in the order of the shop."""

    dishes: list[BasketDish]
    lines: list[BasketLine]
    gone: list[str] = Field(description="Recipes that are no longer public.")
