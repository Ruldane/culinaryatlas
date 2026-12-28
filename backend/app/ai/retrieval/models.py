"""Table of the vectors. Who may see a recipe is read from the recipe, never copied here."""

from enum import StrEnum
from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.orm import Base
from app.infrastructure.vectors import Vector
from app.modules.catalog.models import RecipeVersion


class ChunkKind(StrEnum):
    """The part of a recipe that a text describes."""

    OVERVIEW = "overview"
    INGREDIENTS = "ingredients"
    METHOD = "method"


class RetrievalChunk(Base):
    """One part of one published version, as one model understands it."""

    __tablename__ = "retrieval_chunks"
    __table_args__ = (
        CheckConstraint("kind IN ('overview', 'ingredients', 'method')", name="kind"),
    )

    version_id: Mapped[UUID] = mapped_column(
        ForeignKey(RecipeVersion.id, ondelete="CASCADE"), primary_key=True
    )
    model: Mapped[str] = mapped_column(primary_key=True)
    kind: Mapped[str] = mapped_column(primary_key=True)
    text: Mapped[str]
    embedding: Mapped[list[float]] = mapped_column(Vector())
