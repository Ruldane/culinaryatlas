"""What the endpoints of favorites and collections receive and return."""

from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, StringConstraints

from app.modules.catalog.schemas import RecipeSummary

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)]


class KeptRecipes(BaseModel):
    """One page of kept recipes, the last added first."""

    items: list[RecipeSummary]
    next_cursor: str | None


class CollectionName(BaseModel):
    """Name of a new collection, or a new name."""

    name: Name


class CollectionSummary(BaseModel):
    """A collection in the list of its owner."""

    id: UUID
    name: str
    recipe_count: int


class CollectionList(BaseModel):
    """Collections of the signed-in person, by name."""

    items: list[CollectionSummary]


class CollectionPage(KeptRecipes):
    """A collection with one page of its recipes."""

    id: UUID
    name: str


class CollectionChoice(BaseModel):
    """A collection, and whether it holds the recipe in question."""

    id: UUID
    name: str
    contains: bool


class KeptState(BaseModel):
    """Where the signed-in person keeps one recipe."""

    favorite: bool
    collections: list[CollectionChoice]
