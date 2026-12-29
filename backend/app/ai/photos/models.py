"""Table of the photos being read. The image itself is deleted right after."""

from datetime import datetime
from enum import StrEnum
from typing import Any
from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKey, func, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.orm import Base
from app.modules.accounts.models import User


class PhotoKind(StrEnum):
    """What a photo shows."""

    SHELF = "shelf"
    RECEIPT = "receipt"


class PantryPhoto(Base):
    """A photo and the foods that the model believes it saw. Forgotten after a day."""

    __tablename__ = "pantry_photos"
    __table_args__ = (
        CheckConstraint("status IN ('queued', 'running', 'succeeded', 'failed')", name="status"),
        CheckConstraint("kind IN ('shelf', 'receipt')", name="kind"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("uuidv7()"))
    user_id: Mapped[UUID] = mapped_column(ForeignKey(User.id, ondelete="CASCADE"), index=True)
    kind: Mapped[str] = mapped_column(server_default=text("'shelf'"))
    status: Mapped[str] = mapped_column(server_default=text("'queued'"))
    foods: Mapped[list[dict[str, Any]]] = mapped_column(JSONB, server_default=text("'[]'"))
    # Shop, day and currency, as printed.
    receipt: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    error: Mapped[str | None]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now(), index=True)
