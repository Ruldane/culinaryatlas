"""Table of the recipes that a person tries to name."""

from datetime import datetime
from typing import Any
from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKey, Index, func, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.orm import Base
from app.modules.accounts.models import User
from app.modules.catalog.models import Recipe


class Ghost(Base):
    """A recipe and its clues. The name leaves the server only at the end."""

    __tablename__ = "ghosts"
    __table_args__ = (
        CheckConstraint("status IN ('open', 'found', 'escaped')", name="status"),
        Index("uq_ghosts_open", "user_id", unique=True, postgresql_where=text("status = 'open'")),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("uuidv7()"))
    user_id: Mapped[UUID] = mapped_column(ForeignKey(User.id, ondelete="CASCADE"), index=True)
    recipe_id: Mapped[UUID] = mapped_column(ForeignKey(Recipe.id, ondelete="CASCADE"), index=True)
    # Written at the start: a new recipe on the site must not change their order.
    clues: Mapped[list[dict[str, Any]]] = mapped_column(JSONB)
    revealed: Mapped[int] = mapped_column(server_default="1")
    guesses: Mapped[int] = mapped_column(server_default="0")
    status: Mapped[str] = mapped_column(server_default="open")
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
