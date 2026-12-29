"""Table of the requests to the model outside a conversation. Forgotten after a week."""

from datetime import datetime
from enum import StrEnum
from typing import Any
from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKey, func, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.orm import Base
from app.modules.accounts.models import User
from app.modules.catalog.models import Recipe


class HelpKind(StrEnum):
    """What the cook asks for."""

    # A photo of a handwritten card.
    PHOTO = "photo"
    # A recipe told aloud or typed as it comes.
    STORY = "story"
    # Something goes wrong at the stove.
    RESCUE = "rescue"
    # A dish that someone remembers.
    MEMORY = "memory"
    # What a basket costs in a shop.
    PRICES = "prices"


class KitchenRequest(Base):
    """One request and its checked answer. A photo is deleted right after it was read."""

    __tablename__ = "kitchen_requests"
    __table_args__ = (
        CheckConstraint("kind IN ('photo', 'story', 'rescue', 'memory', 'prices')", name="kind"),
        CheckConstraint("status IN ('queued', 'running', 'succeeded', 'failed')", name="status"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("uuidv7()"))
    user_id: Mapped[UUID] = mapped_column(ForeignKey(User.id, ondelete="CASCADE"), index=True)
    kind: Mapped[str]
    status: Mapped[str] = mapped_column(server_default=text("'queued'"))
    question: Mapped[dict[str, Any]] = mapped_column(JSONB, server_default=text("'{}'"))
    result: Mapped[dict[str, Any]] = mapped_column(JSONB, server_default=text("'{}'"))
    error: Mapped[str | None]
    saved_recipe_id: Mapped[UUID | None] = mapped_column(
        ForeignKey(Recipe.id, ondelete="SET NULL"), index=True
    )
    created_at: Mapped[datetime] = mapped_column(server_default=func.now(), index=True)
