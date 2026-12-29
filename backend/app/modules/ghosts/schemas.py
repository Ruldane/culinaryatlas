"""What the endpoints of the ghost recipes receive and return."""

from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, StringConstraints

from app.modules.catalog.foods import FoodGroup
from app.modules.catalog.schemas import RecipeSummary

Title = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True, min_length=1, max_length=120, pattern=r"^[^\x00-\x1f]*$"
    ),
]


class NewGuess(BaseModel):
    """The name that the person thinks of."""

    model_config = ConfigDict(extra="forbid")

    title: Title


class Clue(BaseModel):
    """One thing that the ghost says. Words of its name are replaced by "…"."""

    kind: Literal["ingredient", "country", "step"]
    text: str


class GhostView(BaseModel):
    """A ghost, as far as it has shown itself."""

    id: UUID
    status: Literal["open", "found", "escaped"]
    # Before anything else: what the dish holds, for those who must avoid it.
    contains: list[FoodGroup]
    clues: list[Clue]
    clues_left: int
    guesses: int
    # Nothing until the end.
    recipe: RecipeSummary | None


class GhostPage(BaseModel):
    """The open ghost, and how many were named."""

    ghost: GhostView | None
    found: int
    escaped: int


class GuessAnswer(BaseModel):
    """Whether the name is right."""

    answer: Literal["found", "close", "no"]
    ghost: GhostView
