"""What the endpoints of the votes receive and return."""

from datetime import date, datetime
from typing import Annotated, Self
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.modules.catalog.schemas import RecipeSummary

Slug = Annotated[str, Field(max_length=200)]


class VoteQuestion(BaseModel):
    """Two to four dishes. Without any, the site chooses three."""

    model_config = ConfigDict(extra="forbid")

    slugs: Annotated[list[Slug], Field(max_length=4)] = []
    day: date
    minutes: Annotated[int, Field(ge=5, le=2880, description="How long the vote is open.")] = 120

    @model_validator(mode="after")
    def check_dishes(self) -> Self:
        """Refuse a choice of one, and the same dish twice."""
        if len(self.slugs) == 1 or len(set(self.slugs)) != len(self.slugs):
            raise ValueError("choose two to four different dishes")
        return self


class NewBallot(BaseModel):
    """The dish that the person wants."""

    model_config = ConfigDict(extra="forbid")

    slug: Slug


class VotedDish(BaseModel):
    """A dish of the vote."""

    recipe: RecipeSummary
    votes: int | None = Field(description="Null while the vote is open.")
    left_out: list[str] = Field(description="What it holds although this reader leaves it out.")


class Vote(BaseModel):
    """A vote, as one person sees it."""

    id: UUID
    day: date
    started_by: str
    yours: bool = Field(description="True: this person started it and can stop it.")
    closes_at: datetime
    open: bool
    dishes: list[VotedDish]
    voted: int
    members: int
    mine: str | None = Field(description="The dish that this person chose.")
    winner: str | None = Field(description="With equal counts, the first in the list.")


class Votes(BaseModel):
    """The latest votes of the home."""

    items: list[Vote]
