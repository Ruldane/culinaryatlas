"""Tables of the family book. Nobody but its owner reads it here."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import ForeignKey, func, true
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.orm import Base
from app.modules.accounts.models import User
from app.modules.catalog.models import Recipe


class FamilyBook(Base):
    """The words around the recipes. One book for each person."""

    __tablename__ = "family_books"

    user_id: Mapped[UUID] = mapped_column(ForeignKey(User.id, ondelete="CASCADE"), primary_key=True)
    # Empty: the printed book takes a title in its language.
    title: Mapped[str] = mapped_column(server_default="")
    dedication: Mapped[str] = mapped_column(server_default="")
    with_notes: Mapped[bool] = mapped_column(server_default=true())
    updated_at: Mapped[datetime] = mapped_column(server_default=func.now(), onupdate=func.now())


class FamilyBookRecipe(Base):
    """A recipe of the book."""

    __tablename__ = "family_book_recipes"

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey(FamilyBook.user_id, ondelete="CASCADE"), primary_key=True
    )
    recipe_id: Mapped[UUID] = mapped_column(
        ForeignKey(Recipe.id, ondelete="CASCADE"), primary_key=True, index=True
    )
    position: Mapped[int]
