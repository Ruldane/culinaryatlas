"""What the endpoints of the shops receive and return."""

from datetime import datetime
from decimal import Decimal
from typing import Annotated
from uuid import UUID

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, StringConstraints

from app.modules.catalog.content import Unit
from app.modules.catalog.schemas import Quantity
from app.modules.planning.schemas import ItemName
from app.modules.postcards.schemas import refuse_link
from app.modules.shops.models import Basis, FoundBy


def _words(minimum: int, maximum: int) -> StringConstraints:
    return StringConstraints(
        strip_whitespace=True, min_length=minimum, max_length=maximum, pattern=r"^[^\x00]*$"
    )


Money = Annotated[Decimal, Field(gt=0, lt=10_000_000, decimal_places=2)]
# A page that anyone can open. No name, no password and no other kind of address.
Page = Annotated[
    str, StringConstraints(max_length=1000, pattern=r"^https://[^\s/@\\\"'<>]+\.[^\s@\\\"'<>]+$")
]
Product = Annotated[str, _words(0, 160), AfterValidator(refuse_link)]


class _Input(BaseModel):
    model_config = ConfigDict(extra="forbid")


class NewShop(_Input):
    """A shop, in the words of the person."""

    name: Annotated[str, _words(1, 80), AfterValidator(refuse_link)]
    place: Annotated[
        str, _words(0, 80), AfterValidator(refuse_link), Field(description="A town, or nothing.")
    ] = ""
    country: Annotated[str, Field(pattern=r"^[A-Z]{2}$")]
    currency: Annotated[str, Field(pattern=r"^[A-Z]{3}$")]


class NewPrice(_Input):
    """The price of a packet, or of a weight."""

    food: ItemName = Field(description="The name that the basket gives.")
    price: Money = Field(description="In the currency of the shop.")
    quantity: Annotated[Decimal, Field(gt=0, le=100_000)] = Field(
        description="What this price pays for: 1 with kg, 12 without a unit for a box of eggs."
    )
    unit: Unit | None = None
    loose: bool = Field(False, description="Weighed for each client, as fruit often is.")
    product: Product = Field("", description="What the shop calls it.")
    basis: Basis = Field(Basis.SHOP, description="other: seen in another shop of the country.")
    source: Page | None = Field(None, description="The page that shows this price.")


class NewPrices(_Input):
    """Several prices of one shop."""

    prices: Annotated[list[NewPrice], Field(min_length=1, max_length=60)]


class PricesNoted(BaseModel):
    """What was written, and what the person had read themselves and keeps."""

    noted: list[str]
    kept: list[str]


class ShopItem(BaseModel):
    """A shop of the person."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    place: str
    country: str
    currency: str


class Shops(BaseModel):
    """The shops, and whether the site can look for prices by itself."""

    items: list[ShopItem]
    can_search: bool


class FoodPrice(BaseModel):
    """A price, where it comes from, and since when."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    product: str
    price: Quantity
    quantity: Quantity
    unit: str | None
    loose: bool
    basis: Basis
    source: str | None
    found_by: FoundBy
    found_on: datetime
    old: bool = Field(description="Seen more than 60 days ago.")


class PricedFood(BaseModel):
    """One food of the basket that has a price."""

    name: str
    needed: str
    packs: int | None = Field(description="Nothing for what is weighed.")
    cost: Quantity
    used: Quantity = Field(description="The part that goes in the dishes.")
    rough: bool = Field(description="The amounts could not be compared well.")
    price: FoodPrice


class UnpricedFood(BaseModel):
    """One food whose price nobody knows yet."""

    name: str
    needed: str


class Estimate(BaseModel):
    """What a basket costs in a shop, roughly. It never counts what it does not know."""

    shop: ShopItem
    total: Quantity
    used: Quantity
    foods: list[PricedFood]
    missing: list[UnpricedFood]
