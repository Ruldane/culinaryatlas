"""Table of the cooking journal. Nobody but the owner ever reads it."""

from datetime import date, datetime
from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKey, Index, Text, func, text
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.orm import Base
from app.modules.accounts.models import User
from app.modules.catalog.models import Recipe


class CookedMeal(Base):
    """One dish, one day. It stays readable when the recipe leaves the site."""

    __tablename__ = "cooked_meals"
    __table_args__ = (
        CheckConstraint("rating BETWEEN 1 AND 5", name="rating"),
        Index("ix_cooked_meals_user_id_cooked_on", "user_id", "cooked_on"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("uuidv7()"))
    user_id: Mapped[UUID] = mapped_column(ForeignKey(User.id, ondelete="CASCADE"))
    recipe_id: Mapped[UUID | None] = mapped_column(
        ForeignKey(Recipe.id, ondelete="SET NULL"), index=True
    )
    # Copied on that day: a stamp of the passport is never taken back.
    title: Mapped[str]
    countries: Mapped[list[str]] = mapped_column(ARRAY(Text), server_default=text("'{}'"))
    cooked_on: Mapped[date]
    rating: Mapped[int | None]
    note: Mapped[str] = mapped_column(server_default="")
    # What to do differently, shown again on the page of the recipe.
    next_time: Mapped[str] = mapped_column(server_default="")
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
