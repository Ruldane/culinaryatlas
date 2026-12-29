"""A recipe without its name."""

from typing import Literal

from pydantic import BaseModel, Field

from culinary_mcp.schemas import RecipeSummary


class Clue(BaseModel):
    """One thing that the ghost says."""

    kind: Literal["ingredient", "country", "step"]
    text: str = Field(description='A word of the name is replaced by "…".')


class Ghost(BaseModel):
    """A ghost, as far as it has shown itself."""

    status: Literal["open", "found", "escaped"]
    contains: list[str] = Field(description="Allergens and other groups in the dish.")
    clues: list[Clue]
    clues_left: int
    guesses: int
    recipe: RecipeSummary | None = Field(
        description="Null until the end: not even this program knows the name."
    )


class GhostPage(BaseModel):
    """The open ghost, and the score."""

    ghost: Ghost | None
    found: int
    escaped: int


class GuessAnswer(BaseModel):
    """Whether the name is right."""

    answer: Literal["found", "close", "no"]
    ghost: Ghost
