"""Tables of a household. Nobody else ever reads them."""

from datetime import datetime
from enum import StrEnum
from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKey, Text, func, text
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
    updated_at: Mapped[datetime] = mapped_column(server_default=func.now())
