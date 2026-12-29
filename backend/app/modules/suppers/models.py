"""Tables of the restaurants of one evening. They are forgotten some weeks later."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKey, func, text
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.orm import Base
from app.modules.accounts.models import User
from app.modules.catalog.models import Recipe


class Supper(Base):
    """An evening. Whoever holds its link reads the menu and books."""

    __tablename__ = "suppers"
    __table_args__ = (CheckConstraint("seats BETWEEN 1 AND 30", name="seats"),)

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("uuidv7()"))
    user_id: Mapped[UUID] = mapped_column(ForeignKey(User.id, ondelete="CASCADE"), index=True)
    link_hash: Mapped[bytes] = mapped_column(unique=True)
    name: Mapped[str]
    opens_at: Mapped[datetime]
    seats: Mapped[int]
    # The money of the evening. It exists nowhere else.
    coin: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


class SupperDish(Base):
    """A line of the menu."""

    __tablename__ = "supper_dishes"
    __table_args__ = (CheckConstraint("price BETWEEN 0 AND 99", name="price"),)

    supper_id: Mapped[UUID] = mapped_column(
        ForeignKey(Supper.id, ondelete="CASCADE"), primary_key=True
    )
    position: Mapped[int] = mapped_column(primary_key=True)
    recipe_id: Mapped[UUID] = mapped_column(ForeignKey(Recipe.id, ondelete="CASCADE"), index=True)
    price: Mapped[int]


class SupperBooking(Base):
    """A table for some people. The host alone reads it."""

    __tablename__ = "supper_bookings"
    __table_args__ = (CheckConstraint("guests BETWEEN 1 AND 8", name="guests"),)

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("uuidv7()"))
    supper_id: Mapped[UUID] = mapped_column(ForeignKey(Supper.id, ondelete="CASCADE"), index=True)
    name: Mapped[str]
    guests: Mapped[int]
    avoids: Mapped[str] = mapped_column(server_default="")
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
