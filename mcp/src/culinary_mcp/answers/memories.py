"""The search for the dish of a memory."""

from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field

from culinary_mcp.schemas import RecipeSummary


class Clue(BaseModel):
    """A question that was answered."""

    question: str
    answer: str


class Guess(BaseModel):
    """A dish that it may be. An AI proposes it, and nothing proves it: say so."""

    name: str
    country: str | None
    why: str
    confidence: Literal["strong", "possible", "faint"]
    recipe: RecipeSummary | None = Field(description="Its recipe on the site, when there is one.")


class MemoryAnswer(BaseModel):
    """What this round found."""

    message: str
    questions: list[str] = Field(description="Ask them to the person. Never answer for them.")
    guesses: list[Guess]


class MemoryRound(BaseModel):
    """One round of the search."""

    id: UUID
    status: Literal["queued", "running", "succeeded", "failed"]
    error: str | None
    round: int
    memory: str
    clues: list[Clue]
    answer: MemoryAnswer | None = Field(description="Null until the status is succeeded.")
