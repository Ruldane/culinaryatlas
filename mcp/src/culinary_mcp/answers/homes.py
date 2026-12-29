"""The home of the person: who shares it, and its votes."""

from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, Field

from culinary_mcp.schemas import RecipeSummary


class Mate(BaseModel):
    """Someone of the home."""

    handle: str
    display_name: str
    you: bool


class Home(BaseModel):
    """The people who share one pantry, one week and their shopping lists."""

    name: str
    members: list[Mate]


class MyHome(BaseModel):
    """Null: the person shares their kitchen with nobody."""

    home: Home | None


class VotedDish(BaseModel):
    """A dish of the vote."""

    recipe: RecipeSummary
    votes: int | None = Field(description="Null while the vote is open.")
    left_out: list[str] = Field(description="What it holds although this person leaves it out.")


class DinnerVote(BaseModel):
    """A vote, as this person sees it."""

    id: UUID
    day: date
    started_by: str
    closes_at: datetime
    open: bool
    dishes: list[VotedDish]
    voted: int
    members: int
    mine: str | None = Field(description="The slug that this person chose.")
    winner: str | None


class DinnerVotes(BaseModel):
    """The latest first."""

    items: list[DinnerVote]
