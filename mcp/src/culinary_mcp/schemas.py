"""What the tools return. Unknown fields of the API are dropped."""

from datetime import datetime
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, Field, ValidationInfo, model_validator

Origin = Literal["user", "imported", "ai"]


class ServiceStatus(BaseModel):
    """State of the platform and of each service it depends on."""

    ready: bool
    checks: dict[str, Literal["ok", "unavailable"]]


class CountryName(BaseModel):
    """A country."""

    code: str
    name: str


class RecipeLink(BaseModel):
    """A public recipe. Cite its title with its link."""

    slug: str = Field(description="Its identifier in the other tools.")
    title: str
    link: str = Field(description="Its page, for a person.")

    @model_validator(mode="before")
    @classmethod
    def add_link(cls, data: Any, info: ValidationInfo) -> Any:  # noqa: ANN401
        """Build the address of the page from the slug."""
        if isinstance(data, dict) and "slug" in data and info.context:
            return data | {"link": f"{info.context['site']}/recipes/{data['slug']}"}
        return data


class RecipeSummary(RecipeLink):
    """A recipe in a list."""

    description: str
    total_minutes: int | None
    difficulty: str | None
    course: str | None = Field(default=None, description="Kind of dish: main, dessert, soup...")
    estimated: list[str] = Field(
        default=[],
        description="Which of these facts an AI estimated: servings, time, difficulty...",
    )
    origin: Origin = Field(description="Who wrote it: a cook, a credited source, or an AI.")
    countries: list[CountryName]


class RecipePage(BaseModel):
    """Some of the recipes found."""

    items: list[RecipeSummary]
    total: int
    approximate: bool = Field(description="True: no recipe has these words, only similar ones.")
    next_cursor: str | None = Field(description="Give it back to read what follows.")


class Ingredient(BaseModel):
    """One line of the list."""

    section: str | None
    text: str


class Step(BaseModel):
    """One step of the method."""

    instruction: str
    duration_seconds: int | None


class Source(BaseModel):
    """Credits that must be shown with an imported recipe."""

    title: str
    url: str
    attribution: str
    license: str
    license_url: str


class Author(BaseModel):
    """The cook."""

    handle: str
    display_name: str


class RecipeText(BaseModel):
    """What a recipe says. What is unknown is null."""

    title: str
    description: str
    origin: Origin
    servings: int | None
    prep_minutes: int | None
    cook_minutes: int | None
    total_minutes: int | None
    difficulty: str | None
    course: str | None = Field(default=None, description="Kind of dish: main, dessert, soup...")
    estimated: list[str] = Field(
        default=[],
        description="Which of these facts an AI estimated: servings, time, difficulty...",
    )
    ingredients: list[Ingredient]
    steps: list[Step]
    contains: list[str] = Field(description="Allergens and groups that the ingredients name.")
    unchecked: list[str] = Field(description="Ingredients that can hold more than their name.")
    adapted_from: RecipeLink | None
    source: Source | None


class Recipe(RecipeText, RecipeLink):
    """A whole public recipe."""

    author: Author | None
    countries: list[CountryName]


class Cuisine(BaseModel):
    """A cuisine of the atlas."""

    slug: str = Field(description="Give it to search_recipes as `cuisine`.")
    name: str
    recipe_count: int


class Cuisines(BaseModel):
    """Cuisines with at least one recipe."""

    items: list[Cuisine]


class Match(BaseModel):
    """A recipe with what is there and what is missing."""

    recipe: RecipeSummary
    have: list[str]
    missing: list[str]
    unchecked: list[str]


class Matches(BaseModel):
    """The best matches first."""

    items: list[Match]
    unknown: list[str] = Field(description="Ingredients that the lists do not know.")
    left_out_groups: list[str] = Field(description="Asked now, or saved by the person.")
    left_out_foods: list[str]


class RunStarted(BaseModel):
    """A request in progress. Read it with get_assistant_run after a few seconds."""

    id: UUID
    status: str


class Suggestion(BaseModel):
    """A recipe of the atlas, and why it answers."""

    recipe: RecipeSummary
    why: str


class RunAnswer(BaseModel):
    """The checked result."""

    kind: Literal["recipes", "recipe", "question", "nothing", "declined"]
    written_by: Literal["ai", "site"]
    fallback: str | None
    message: str
    enough: bool
    recipes: list[Suggestion]
    recipe: RecipeText | None = Field(description="Written by an AI, private and never tested.")
    changes: list[str]
    notes: list[str] = Field(description="Safety notes. Always show them to the person.")

    @model_validator(mode="after")
    def explain_notes(self) -> "RunAnswer":
        """Replace the codes of the API by sentences."""
        self.notes = [NOTES.get(note, note) for note in self.notes]
        return self


class AssistantRun(RunStarted):
    """A request to the assistant. `status` ends as succeeded, failed or canceled."""

    question: str
    stage: str | None
    error: str | None
    created_at: datetime
    answer: RunAnswer | None


NOTES = {
    "poultry": "Poultry is done at 74 °C (165 °F) in the thickest part.",
    "ground_meat": "Ground meat is done at 71 °C (160 °F) in the center.",
    "whole_meat": "Whole cuts are safe from 63 °C (145 °F), after 3 minutes of rest.",
    "fish": "Fish is done at 63 °C (145 °F), or when it is opaque and flakes easily.",
    "eggs": "Cook eggs until the yolk is firm, and egg dishes to 71 °C (160 °F).",
    "appliance": "Machines differ. The time is a guess: check early.",
    "allergens": "With an allergy, read every label. Traces cannot be seen here.",
    "vulnerable": "Babies, pregnant, older and ill people need more care. Ask a professional.",
    "health": "This is not medical advice. Ask a health professional.",
}
