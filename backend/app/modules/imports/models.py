"""Table of the pages that an administrator asked to import."""

from datetime import datetime
from enum import StrEnum
from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKey, Index, func, text
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.orm import Base
from app.modules.accounts.models import User
from app.modules.catalog.models import Country, Recipe


class ImportStatus(StrEnum):
    """Where a page is."""

    WAITING = "waiting"
    # In the queue of the administrators, or decided since.
    STAGED = "staged"
    REFUSED = "refused"


class ImportItem(Base):
    """One page. The row stays after the recipe is deleted, so that it never comes back."""

    __tablename__ = "import_items"
    __table_args__ = (
        CheckConstraint("status IN ('waiting', 'staged', 'refused')", name="status"),
        CheckConstraint("(status = 'refused') = (reason IS NOT NULL)", name="reason"),
        Index("ix_import_items_waiting", "id", postgresql_where=text("status = 'waiting'")),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("uuidv7()"))
    page: Mapped[str] = mapped_column(unique=True)
    country_code: Mapped[str] = mapped_column(ForeignKey(Country.code))
    status: Mapped[str] = mapped_column(server_default=text("'waiting'"))
    # A stable code, translated by the interface.
    reason: Mapped[str | None]
    # Finds the same recipe under another title.
    content_hash: Mapped[str | None] = mapped_column(unique=True)
    recipe_id: Mapped[UUID | None] = mapped_column(
        ForeignKey(Recipe.id, ondelete="SET NULL"), index=True
    )
    requested_by: Mapped[UUID | None] = mapped_column(ForeignKey(User.id, ondelete="SET NULL"))
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(server_default=func.now())
