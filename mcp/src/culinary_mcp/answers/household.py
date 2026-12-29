"""What a person keeps in their kitchen: private, behind its own permission."""

from datetime import date, datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field

from culinary_mcp.schemas import RecipeSummary

Slot = Literal["breakfast", "lunch", "dinner", "snack"]


class PantryEntry(BaseModel):
    """Something at home."""

    name: str
    quantity: float | None
    unit: str | None
    expires_on: date | None
    frozen: bool


class Pantry(BaseModel):
    """What is at home, what must be used first at the top."""

    items: list[PantryEntry]


class ExpiringFood(BaseModel):
    """A food with its date."""

    name: str
    expires_on: date


class WasteMatch(BaseModel):
    """A recipe with what is there and what is missing."""

    recipe: RecipeSummary
    have: list[str]
    missing: list[str]


class WasteIdea(BaseModel):
    """A meal that uses it in time."""

    day: date
    match: WasteMatch
    saves: list[ExpiringFood]


class WastePlan(BaseModel):
    """Meals for the free evenings. Nothing is planned until the person agrees."""

    ideas: list[WasteIdea]
    left: list[ExpiringFood] = Field(description="What no recipe could use in time.")


class NextBuy(BaseModel):
    """One food, and what it opens."""

    name: str
    count: int
    recipes: list[RecipeSummary]


class NextBuys(BaseModel):
    """The single foods that open the most recipes."""

    ready: int = Field(description="Recipes that can be cooked now.")
    items: list[NextBuy]


class JournalEntry(BaseModel):
    """A dish on a day, in the private journal of the person."""

    title: str
    cooked_on: date
    rating: int | None
    note: str
    next_time: str = Field(description="What the person wants to change next time.")
    recipe: RecipeSummary | None = Field(description="Null when it is no longer public.")


class Journal(BaseModel):
    """One page, the latest day first."""

    items: list[JournalEntry]
    next_before: UUID | None = Field(description="Give it back to read what follows.")


class Stamp(BaseModel):
    """A country that the person has cooked."""

    code: str
    name: str
    continent: str
    times: int
    first_on: date
    dishes: list[str]


class Continent(BaseModel):
    """How much of a continent was cooked."""

    name: str
    cooked: int
    total: int


class Passport(BaseModel):
    """The newest stamp first, and where to go next."""

    stamps: list[Stamp]
    continents: list[Continent]
    next: list[RecipeSummary]


class MealBatch(BaseModel):
    """The cooking that a meal comes from, when it was cooked for several."""

    id: UUID
    cooked_on: date
    kept: Literal["fridge", "freezer"] | None = Field(description="Null: eaten when cooked.")
    cooks: int = Field(description="Servings of this dish in the whole cooking.")


class Meal(BaseModel):
    """A recipe on a day."""

    day: date
    slot: Slot
    servings: int | None
    recipe: RecipeSummary | None = Field(description="Null when it is no longer public.")
    batch: MealBatch | None = None


class MealPlan(BaseModel):
    """The meals of a period, in order."""

    items: list[Meal]


class ListSummary(BaseModel):
    """A shopping list among the others."""

    id: UUID
    name: str
    created_at: datetime
    left: int
    bought: int


class ShoppingLists(BaseModel):
    """The latest first."""

    items: list[ListSummary]


class ShoppingItem(BaseModel):
    """One line."""

    id: UUID
    name: str
    quantity: float | None
    unit: str | None
    sources: list[str] = Field(description="Recipes that ask for it.")
    at_home: Literal["pantry", "staple"] | None = Field(
        description="Probably there already: to check, not to buy."
    )
    bought: bool


class ShoppingList(BaseModel):
    """A list with its lines."""

    id: UUID
    name: str
    items: list[ShoppingItem]


class KeptRecipe(BaseModel):
    """A recipe that is now among the favorites."""

    slug: str


class Favorites(BaseModel):
    """The last added first."""

    items: list[RecipeSummary]
    next_cursor: str | None = Field(description="Give it back to read what follows.")


class SuggestionReason(BaseModel):
    """Why a recipe is here."""

    kind: Literal["country", "food", "cook", "new"]
    name: str | None
    because: str | None = Field(description="The title of a recipe that the person kept.")


class SuggestedRecipe(BaseModel):
    """A recipe with its reason."""

    recipe: RecipeSummary
    reason: SuggestionReason


class Suggestions(BaseModel):
    """Recipes to discover."""

    personal: bool = Field(description="False: only the newest, the person did not agree to more.")
    items: list[SuggestedRecipe]


class Reminder(BaseModel):
    """Something to do before the day of a meal, in the words of the recipe."""

    due: date
    kind: Literal["thaw", "soak", "marinate", "chill", "rest"]
    must: bool = Field(description="False: better, not needed.")
    late: bool = Field(description="Its evening is over: the meal should wait.")
    text: str
    step: int | None = Field(description="Null: it is an ingredient, or something frozen.")
    meal: Meal


class Reminders(BaseModel):
    """The most urgent first."""

    items: list[Reminder]
