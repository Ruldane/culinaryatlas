"""What the tools of the family book answer."""

from pydantic import BaseModel, Field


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


class FamilyBook(BaseModel):
    """The book as it stands. The person prints it on the site, at /book."""

    title: str
    dedication: str
    with_notes: bool = Field(description="The private notes of the journal are printed too.")
    recipes: list[BookRecipe]
    gone: int = Field(description="Chosen once, and no longer readable.")
    ideas: BookIdeas
