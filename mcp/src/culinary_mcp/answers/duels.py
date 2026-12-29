"""Two versions of one dish, and a vote."""

from datetime import date
from uuid import UUID

from pydantic import BaseModel, Field

from culinary_mcp.schemas import RecipeSummary


class Corner(BaseModel):
    """One of the two dishes."""

    recipe: RecipeSummary
    cooked: bool = Field(description="The person has it in their journal.")
    votes: int | None = Field(description="Null until the person votes, or until the end.")


class Duel(BaseModel):
    """A duel, as the person sees it."""

    id: UUID
    left: Corner
    right: Corner
    closes_on: date
    closed: bool
    voters: int
    my_vote: str | None = Field(description="The slug of the dish that the person chose.")
    can_vote: bool = Field(description="The vote is open, and the person cooked both.")


class Duels(BaseModel):
    """The open duels first."""

    items: list[Duel]
