"""Restaurants of one evening."""

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field, ValidationInfo, model_validator

from culinary_mcp.answers.links import LINK, write_link
from culinary_mcp.schemas import RecipeSummary


class MenuLine(BaseModel):
    """A dish and its price in play money."""

    recipe: RecipeSummary
    price: int


class Table(BaseModel):
    """A booking. The name and what they avoid stay on the site."""

    guests: int


class Restaurant(BaseModel):
    """A restaurant of the person."""

    id: UUID
    name: str
    opens_at: datetime
    coin: str
    seats: int
    seats_left: int
    dishes: list[MenuLine]
    bookings: list[Table] = Field(
        description="Tables. Who comes and what they avoid is on the site: the person reads it."
    )


class Restaurants(BaseModel):
    """The latest evening first."""

    items: list[Restaurant]


class RestaurantOpened(BaseModel):
    """The restaurant, and its link."""

    supper: Restaurant
    link: str = Field(description=LINK)

    @model_validator(mode="before")
    @classmethod
    def add_link(cls, data: Any, info: ValidationInfo) -> Any:  # noqa: ANN401
        """Build the address where the guests book."""
        return write_link(data, info, "/table-for-you")
