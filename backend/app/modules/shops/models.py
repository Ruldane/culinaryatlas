"""Tables of the shops of a person. Nobody else reads them."""

from datetime import datetime
from decimal import Decimal
from enum import StrEnum
from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKey, Numeric, UniqueConstraint, func, text
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.orm import Base
from app.modules.accounts.models import User
from app.modules.catalog.models import Country


class Basis(StrEnum):
    """Where a price was seen."""

    # In this shop, or on the site of its brand.
    SHOP = "shop"
    # In another shop of the same country: it only gives an idea.
    OTHER = "other"


class FoundBy(StrEnum):
    """Who wrote a price."""

    PERSON = "person"
    # A program with an access token, such as the MCP server.
    PROGRAM = "program"
    # The model of the site.
    ASSISTANT = "assistant"
    # A till receipt that the person confirmed: what was really paid.
    RECEIPT = "receipt"


class Shop(Base):
    """A shop where the person goes."""

    __tablename__ = "shops"
    __table_args__ = (CheckConstraint("currency ~ '^[A-Z]{3}$'", name="currency"),)

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("uuidv7()"))
    user_id: Mapped[UUID] = mapped_column(ForeignKey(User.id, ondelete="CASCADE"), index=True)
    name: Mapped[str]
    # A town or a district, only if the person wants to say it.
    place: Mapped[str] = mapped_column(server_default="")
    country: Mapped[str] = mapped_column(ForeignKey(Country.code, ondelete="RESTRICT"), index=True)
    currency: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


class ShopPrice(Base):
    """The last price of one food in one shop, for a packet or for a weight."""

    __tablename__ = "shop_prices"
    __table_args__ = (
        UniqueConstraint("shop_id", "key"),
        CheckConstraint("price > 0", name="price"),
        CheckConstraint("quantity > 0", name="quantity"),
        CheckConstraint("basis IN ('shop', 'other')", name="basis"),
        CheckConstraint(
            "found_by IN ('person', 'program', 'assistant', 'receipt')", name="found_by"
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("uuidv7()"))
    shop_id: Mapped[UUID] = mapped_column(ForeignKey(Shop.id, ondelete="CASCADE"))
    # The words of the food in the singular, as in the pantry.
    key: Mapped[str]
    food: Mapped[str]
    # What the shop calls it.
    product: Mapped[str] = mapped_column(server_default="")
    price: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    quantity: Mapped[Decimal] = mapped_column(Numeric)
    unit: Mapped[str | None]
    # Weighed for each client, so that nobody pays for a whole packet.
    loose: Mapped[bool] = mapped_column(server_default=text("false"))
    basis: Mapped[str]
    source: Mapped[str | None]
    found_by: Mapped[str]
    found_on: Mapped[datetime] = mapped_column(server_default=func.now())
