"""What the endpoints of the duels receive and return."""

from datetime import date
from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.modules.catalog.schemas import RecipeSummary

Slug = Annotated[str, Field(max_length=200)]


class _Input(BaseModel):
    model_config = ConfigDict(extra="forbid")


class NewDuel(_Input):
    """Two public recipes, and the last day of the vote."""

    left: Slug
    right: Slug
    closes_on: date


class NewVote(_Input):
    """The better one of the two."""

    slug: Slug


class Corner(BaseModel):
    """One of the two dishes, for the person who asks."""

    recipe: RecipeSummary
    cooked: bool = Field(description="The person has it in their journal.")
    votes: int | None = Field(description="Null until the person votes, or until the end.")


class DuelView(BaseModel):
    """A duel, as one person sees it."""

    id: UUID
    left: Corner
    right: Corner
    closes_on: date
    closed: bool
    voters: int
    my_vote: str | None = Field(description="The slug of the dish that the person chose.")
    can_vote: bool = Field(description="The vote is open, and the person cooked both.")
    can_withdraw: bool = Field(description="The person proposed it, and nobody else voted.")


class Duels(BaseModel):
    """The open duels, the first to close first, then the last closed ones."""

    items: list[DuelView]
