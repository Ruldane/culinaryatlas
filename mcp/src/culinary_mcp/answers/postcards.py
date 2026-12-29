"""Dishes sent as postcards."""

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field, ValidationInfo, model_validator

from culinary_mcp.answers.links import LINK, write_link
from culinary_mcp.schemas import CountryName, RecipeSummary


class Postcard(BaseModel):
    """A card that the person wrote."""

    id: UUID
    to: str
    words: str
    signature: str
    country: CountryName | None = Field(description="The country of the stamp.")
    recipe: RecipeSummary | None = Field(description="Null when it is no longer public.")
    written_at: datetime
    opened_at: datetime | None


class Postcards(BaseModel):
    """The cards of the person, the latest first."""

    items: list[Postcard]


class PostcardCreated(BaseModel):
    """The card, and its link."""

    postcard: Postcard
    link: str = Field(description=LINK)

    @model_validator(mode="before")
    @classmethod
    def add_link(cls, data: Any, info: ValidationInfo) -> Any:  # noqa: ANN401
        """Build the address that opens the card."""
        return write_link(data, info, "/card")
