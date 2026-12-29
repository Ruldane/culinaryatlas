"""What the model must return for each task. Limits of length are checked after it answers."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

from app.modules.catalog.content import Course, Difficulty, Unit
from app.modules.catalog.foods import FoodGroup


class _Output(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Understood(_Output):
    """What the person wants, in fields that the search can use."""

    intent: Literal["find", "create", "other"]
    search: Annotated[str, Field(max_length=400)]
    ingredients: Annotated[list[str], Field(max_length=30)]
    leave_out_groups: list[FoodGroup]
    leave_out_foods: Annotated[list[str], Field(max_length=30)]
    max_minutes: Annotated[int, Field(gt=0)] | None
    servings: Annotated[int, Field(gt=0, le=100)] | None
    question_back: Annotated[str, Field(max_length=400)] | None


class Pick(_Output):
    """A recipe of the website that helps."""

    id: str
    why: Annotated[str, Field(max_length=500)]


class Answer(_Output):
    """An answer made from the recipes that were found."""

    message: Annotated[str, Field(min_length=1, max_length=1500)]
    recipes: list[Pick]
    enough: bool


class WrittenIngredient(_Output):
    """One line of the list."""

    quantity: Annotated[str, Field(max_length=40)]
    unit: Unit | None
    name: Annotated[str, Field(min_length=1, max_length=200)]
    note: Annotated[str, Field(max_length=200)]


class WrittenStep(_Output):
    """One step, with its time."""

    instruction: Annotated[str, Field(min_length=1, max_length=2000)]
    minutes: Annotated[int, Field(ge=0, le=1440)] | None


class WrittenRecipe(_Output):
    """A whole recipe, new or adapted."""

    message: Annotated[str, Field(max_length=1000)]
    title: Annotated[str, Field(min_length=1, max_length=120)]
    description: Annotated[str, Field(min_length=1, max_length=600)]
    servings: Annotated[int, Field(gt=0, le=100)]
    prep_minutes: Annotated[int, Field(ge=0, le=20160)]
    cook_minutes: Annotated[int, Field(ge=0, le=20160)]
    total_minutes: Annotated[int, Field(gt=0, le=20160)]
    difficulty: Difficulty
    ingredients: Annotated[list[WrittenIngredient], Field(min_length=1, max_length=80)]
    steps: Annotated[list[WrittenStep], Field(min_length=1, max_length=60)]
    leaves_out_groups: list[FoodGroup]
    leaves_out_foods: Annotated[list[str], Field(max_length=30)]
    changes: Annotated[list[Annotated[str, Field(max_length=400)]], Field(max_length=30)]


class KeptRecipe(_Output):
    """A recipe of the person, put in order. What was not said stays empty."""

    title: Annotated[str, Field(max_length=120)]
    description: Annotated[str, Field(max_length=600)]
    servings: Annotated[int, Field(gt=0, le=100)] | None
    prep_minutes: Annotated[int, Field(ge=0, le=20160)] | None
    cook_minutes: Annotated[int, Field(ge=0, le=20160)] | None
    total_minutes: Annotated[int, Field(ge=0, le=20160)] | None
    ingredients: Annotated[list[WrittenIngredient], Field(max_length=80)]
    steps: Annotated[list[WrittenStep], Field(max_length=60)]
    doubts: Annotated[list[Annotated[str, Field(max_length=300)]], Field(max_length=20)]
    original: Annotated[str, Field(max_length=8000)]


class EstimatedFacts(_Output):
    """What a recipe does not say. The page shows it as an estimate."""

    servings: Annotated[int, Field(gt=0, le=100)]
    prep_minutes: Annotated[int, Field(ge=0, le=10080)]
    cook_minutes: Annotated[int, Field(ge=0, le=10080)]
    total_minutes: Annotated[int, Field(gt=0, le=20160)]
    difficulty: Difficulty
    course: Course


class RescuePlan(_Output):
    """What to do with a dish that goes wrong."""

    throw_away: bool
    message: Annotated[str, Field(max_length=500)]
    now: Annotated[list[Annotated[str, Field(max_length=300)]], Field(max_length=5)]
    next_time: Annotated[str, Field(max_length=500)]


class MemoryGuess(_Output):
    """A dish that the memory may be about."""

    name: Annotated[str, Field(min_length=1, max_length=120)]
    country: Annotated[str, Field(max_length=2)] | None
    why: Annotated[str, Field(min_length=1, max_length=500)]
    confidence: Literal["strong", "possible", "faint"]
    recipe: str | None


class MemoryCase(_Output):
    """What the detective of lost dishes says after one round."""

    message: Annotated[str, Field(min_length=1, max_length=600)]
    questions: Annotated[list[Annotated[str, Field(max_length=300)]], Field(max_length=3)]
    guesses: Annotated[list[MemoryGuess], Field(max_length=3)]


class SeenFood(_Output):
    """A food in a photo."""

    name: Annotated[str, Field(min_length=1, max_length=60)]
    quantity: Annotated[float, Field(gt=0, le=100_000)] | None
    unit: Unit | None
    sure: bool


class SeenFoods(_Output):
    """The foods of a photo."""

    foods: Annotated[list[SeenFood], Field(max_length=50)]


class BoughtFood(_Output):
    """One line of a till receipt."""

    name: Annotated[str, Field(min_length=1, max_length=60)]
    product: Annotated[str, Field(max_length=160)]
    packs: Annotated[int, Field(ge=1, le=100)]
    quantity: Annotated[float, Field(gt=0, le=100_000)] | None
    unit: Unit | None
    price: Annotated[float, Field(gt=0, lt=10_000_000)] | None
    loose: bool
    sure: bool


class SeenReceipt(_Output):
    """What a till receipt says."""

    shop: Annotated[str, Field(max_length=80)]
    day: str | None
    currency: Annotated[str, Field(pattern="^[A-Z]{3}$")] | None
    foods: Annotated[list[BoughtFood], Field(max_length=60)]


class TranslatedLine(_Output):
    """One line of the list. Its quantity is not here: it does not change."""

    name: str
    note: str
    section: str


class TranslatedRecipe(_Output):
    """The texts of a recipe in another language."""

    title: str
    description: str
    ingredients: list[TranslatedLine]
    steps: list[str]


class FoundPrice(_Output):
    """A price that a page shows."""

    food: str
    product: Annotated[str, Field(max_length=160)]
    price: float
    currency: str
    quantity: float
    unit: Unit | None
    loose: bool
    basis: Literal["shop", "other"]
    source: str


class FoundPrices(_Output):
    """What the search found. A food without a price is left out."""

    prices: list[FoundPrice]
