"""Shops, and what a basket costs there. Every amount is approximate."""

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field


class Shop(BaseModel):
    """A shop of the person."""

    id: UUID
    name: str
    place: str
    country: str
    currency: str


class Shops(BaseModel):
    """The shops of the person."""

    items: list[Shop]
    can_search: bool = Field(description="Whether search_shop_prices is open to this person.")


class SeenPrice(BaseModel):
    """A price, where it comes from, and since when."""

    product: str
    price: str
    quantity: str
    unit: str | None
    basis: Literal["shop", "other"] = Field(description="other: another shop of the country.")
    source: str | None
    found_by: Literal["person", "program", "assistant"]
    found_on: datetime
    old: bool = Field(description="Seen more than 60 days ago: worth looking again.")


class PricedFood(BaseModel):
    """One food that has a price."""

    name: str
    needed: str
    packs: int | None
    cost: str
    used: str = Field(description="The part that goes in the dishes.")
    rough: bool = Field(description="The amounts could not be compared well.")
    price: SeenPrice


class UnpricedFood(BaseModel):
    """One food without a price."""

    name: str
    needed: str


class Estimate(BaseModel):
    """What a basket costs, roughly. Say that it is an estimate, and what it does not count."""

    shop: Shop
    total: str = Field(description="Whole packets. Without the foods in missing.")
    used: str = Field(description="The part that goes in the dishes.")
    foods: list[PricedFood]
    missing: list[UnpricedFood]


class PricesNoted(BaseModel):
    """What was written, and what the person had read themselves and keeps."""

    noted: list[str]
    kept: list[str]


class PriceSearch(BaseModel):
    """A search by the model of the site. The prices are then in estimate_basket."""

    id: UUID
    shop_id: UUID
    status: Literal["queued", "running", "succeeded", "failed"]
    error: str | None
    asked: list[str]
    found: list[str]
    not_found: list[str]
