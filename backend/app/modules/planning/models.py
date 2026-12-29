"""Tables of the plan and of the shopping lists. Only the owner and their home read them."""

from datetime import date, datetime
from decimal import Decimal
from enum import StrEnum
from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKey, Index, Numeric, Text, func, text
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.orm import Base
from app.modules.accounts.models import User
from app.modules.catalog.models import Recipe


class Slot(StrEnum):
    """The meals of a day, in their order."""

    BREAKFAST = "breakfast"
    LUNCH = "lunch"
    DINNER = "dinner"
    SNACK = "snack"


class AtHome(StrEnum):
    """Why an item is probably not worth buying."""

    PANTRY = "pantry"
    STAPLE = "staple"


class MealPlanEntry(Base):
    """One recipe on one day."""

    __tablename__ = "meal_plan_entries"
    __table_args__ = (
        CheckConstraint("slot IN ('breakfast', 'lunch', 'dinner', 'snack')", name="slot"),
        CheckConstraint("servings BETWEEN 1 AND 100", name="servings"),
        Index("ix_meal_plan_entries_user_id_day", "user_id", "day"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("uuidv7()"))
    user_id: Mapped[UUID] = mapped_column(ForeignKey(User.id, ondelete="CASCADE"))
    recipe_id: Mapped[UUID] = mapped_column(ForeignKey(Recipe.id, ondelete="CASCADE"), index=True)
    day: Mapped[date]
    slot: Mapped[str]
    # Nothing when the recipe does not say how many it serves: it is then cooked as written.
    servings: Mapped[int | None]
    # When the home was told what to do the evening before.
    reminded_at: Mapped[datetime | None]


class ShoppingList(Base):
    """What to buy."""

    __tablename__ = "shopping_lists"

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("uuidv7()"))
    user_id: Mapped[UUID] = mapped_column(ForeignKey(User.id, ondelete="CASCADE"), index=True)
    name: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


class ShoppingItem(Base):
    """One line of a list."""

    __tablename__ = "shopping_items"
    __table_args__ = (
        CheckConstraint("quantity > 0", name="quantity"),
        CheckConstraint("unit IS NULL OR quantity IS NOT NULL", name="unit"),
        CheckConstraint("at_home IN ('pantry', 'staple')", name="at_home"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("uuidv7()"))
    list_id: Mapped[UUID] = mapped_column(
        ForeignKey(ShoppingList.id, ondelete="CASCADE"), index=True
    )
    name: Mapped[str]
    quantity: Mapped[Decimal | None] = mapped_column(Numeric)
    unit: Mapped[str | None]
    # Titles of the recipes that ask for it.
    sources: Mapped[list[str]] = mapped_column(ARRAY(Text), server_default=text("'{}'"))
    at_home: Mapped[str | None]
    bought: Mapped[bool] = mapped_column(server_default=text("false"))
