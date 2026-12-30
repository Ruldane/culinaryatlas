"""What the endpoints of the family book receive and return."""

from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from app.infrastructure.paper import Language

MOST_RECIPES = 60

Title = Annotated[
    str, StringConstraints(strip_whitespace=True, max_length=80, pattern="^[^\x00]*$")
]
Dedication = Annotated[
    str, StringConstraints(strip_whitespace=True, max_length=600, pattern="^[^\x00]*$")
]
Slugs = Annotated[list[Annotated[str, Field(max_length=200)]], Field(max_length=MOST_RECIPES)]


class _Input(BaseModel):
    model_config = ConfigDict(extra="forbid")


class BookChange(_Input):
    """The whole book, as the person wants it."""

    title: Title = ""
    dedication: Dedication = ""
    with_notes: Annotated[bool, Field(description="Print the notes of the journal.")] = True
    slugs: Annotated[Slugs, Field(description="In the order of the pages.")]


class BookAddition(_Input):
    """Recipes to put at the end. The words are kept only where the book has none yet."""

    slugs: Slugs = []
    title: Title = ""
    dedication: Dedication = ""


class PrintedBook(_Input):
    """How to print it."""

    language: Language = "en"


class BookRecipe(BaseModel):
    """A recipe that can be printed."""

    slug: str
    title: str
    mine: bool


class BookIdeas(BaseModel):
    """Recipes that the person could add."""

    mine: list[BookRecipe]
    cooked: list[BookRecipe]
    favorites: list[BookRecipe]


class BookPage(BaseModel):
    """The book, and what could go in it."""

    title: str
    dedication: str
    with_notes: bool
    recipes: list[BookRecipe]
    gone: int = Field(description="Chosen once, and no longer readable. They are not printed.")
    ideas: BookIdeas
