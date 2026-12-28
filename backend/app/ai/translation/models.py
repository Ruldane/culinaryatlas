"""Table of the translations. One per version and language, shared by everyone."""

from datetime import datetime
from typing import Any
from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKey, func, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.orm import Base
from app.modules.catalog.models import RecipeVersion


class RecipeTranslation(Base):
    """What a model wrote from one version. A new version needs a new translation."""

    __tablename__ = "recipe_translations"
    __table_args__ = (
        CheckConstraint("status IN ('queued', 'running', 'succeeded', 'failed')", name="status"),
        CheckConstraint("language IN ('en', 'fr')", name="language"),
    )

    version_id: Mapped[UUID] = mapped_column(
        ForeignKey(RecipeVersion.id, ondelete="CASCADE"), primary_key=True
    )
    language: Mapped[str] = mapped_column(primary_key=True)
    status: Mapped[str] = mapped_column(server_default=text("'queued'"))
    content: Mapped[dict[str, Any] | None] = mapped_column(JSONB(none_as_null=True))
    error: Mapped[str | None]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
