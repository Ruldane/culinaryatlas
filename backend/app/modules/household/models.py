"""Tables of a household. The preferences are personal; the home shares the pantry."""

from datetime import date, datetime
from decimal import Decimal
from enum import StrEnum
from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKey, Numeric, Text, UniqueConstraint, func, text
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.orm import Base
from app.modules.accounts.models import User


class Appliance(StrEnum):
    """What a kitchen can have."""

    OVEN = "oven"
    STOVETOP = "stovetop"
    MICROWAVE = "microwave"
    AIR_FRYER = "air_fryer"
    SLOW_COOKER = "slow_cooker"
    PRESSURE_COOKER = "pressure_cooker"
    RICE_COOKER = "rice_cooker"
    STEAMER = "steamer"
    GRILL = "grill"
    BLENDER = "blender"
    STAND_MIXER = "stand_mixer"


class UserPreferences(Base):
    """Without a row, nothing was said."""

    __tablename__ = "user_preferences"
    __table_args__ = (CheckConstraint("household_size BETWEEN 1 AND 20", name="household_size"),)

    user_id: Mapped[UUID] = mapped_column(ForeignKey(User.id, ondelete="CASCADE"), primary_key=True)
    household_size: Mapped[int | None]
    excluded_groups: Mapped[list[str]] = mapped_column(ARRAY(Text), server_default=text("'{}'"))
    excluded_foods: Mapped[list[str]] = mapped_column(ARRAY(Text), server_default=text("'{}'"))
    appliances: Mapped[list[str]] = mapped_column(ARRAY(Text), server_default=text("'{}'"))
    personal_suggestions: Mapped[bool] = mapped_column(server_default=text("false"))
    updated_at: Mapped[datetime] = mapped_column(server_default=func.now())


class PantryItem(Base):
    """Something at home."""

    __tablename__ = "pantry_items"
    __table_args__ = (
        # Two packets with the same date are one item with a larger quantity.
        UniqueConstraint(
            "user_id", "key", "unit", "expires_on", "frozen", postgresql_nulls_not_distinct=True
        ),
        CheckConstraint("quantity > 0", name="quantity"),
        CheckConstraint("unit IS NULL OR quantity IS NOT NULL", name="unit"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("uuidv7()"))
    user_id: Mapped[UUID] = mapped_column(ForeignKey(User.id, ondelete="CASCADE"))
    name: Mapped[str]
    # The words of the name in the singular, to find it again.
    key: Mapped[str]
    quantity: Mapped[Decimal | None] = mapped_column(Numeric)
    unit: Mapped[str | None]
    expires_on: Mapped[date | None]
    frozen: Mapped[bool] = mapped_column(server_default=text("false"))
