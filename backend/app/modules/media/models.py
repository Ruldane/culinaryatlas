"""Table of the uploaded photos."""

from datetime import datetime
from enum import StrEnum
from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKey, func, text
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.orm import Base
from app.modules.accounts.models import User


class MediaStatus(StrEnum):
    """Steps of a photo. Only a ready one can be shown."""

    PROCESSING = "processing"
    READY = "ready"
    REFUSED = "refused"


class MediaAsset(Base):
    """One photo. Its words and its rights belong to the recipe version that shows it."""

    __tablename__ = "media_assets"
    __table_args__ = (
        CheckConstraint("status IN ('processing', 'ready', 'refused')", name="status"),
        CheckConstraint("status <> 'ready' OR width > 0 AND height > 0", name="size"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("uuidv7()"))
    # Empty for a photo that the site imported.
    owner_id: Mapped[UUID | None] = mapped_column(
        ForeignKey(User.id, ondelete="SET NULL"), index=True
    )
    # Random part of the file names in the store.
    folder: Mapped[str] = mapped_column(unique=True)
    status: Mapped[str] = mapped_column(server_default=text("'processing'"))
    width: Mapped[int | None]
    height: Mapped[int | None]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
