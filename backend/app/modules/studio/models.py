"""Tables of the recipes that are being written, and of the decisions about them."""

from datetime import datetime
from enum import StrEnum
from typing import Any
from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKey, func, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.orm import Base
from app.modules.accounts.models import User
from app.modules.catalog.models import Recipe, RecipeVersion
from app.modules.media.models import MediaAsset


class DraftStatus(StrEnum):
    """Where the latest changes of a recipe are."""

    EDITING = "editing"
    SUBMITTED = "submitted"
    RETURNED = "returned"
    # Readers see exactly these words.
    PUBLISHED = "published"


class Decision(StrEnum):
    """What an administrator can decide."""

    APPROVED = "approved"
    RETURNED = "returned"
    RETRACTED = "retracted"
    RESTORED = "restored"


class RecipeDraft(Base):
    """The words being written, possibly incomplete. Readers never see them."""

    __tablename__ = "recipe_drafts"
    __table_args__ = (
        CheckConstraint(
            "status IN ('editing', 'submitted', 'returned', 'published')", name="status"
        ),
        CheckConstraint("origin IN ('user', 'imported', 'ai')", name="origin"),
        CheckConstraint(
            "(status = 'submitted') = (submitted_version_id IS NOT NULL)", name="submitted"
        ),
    )

    recipe_id: Mapped[UUID] = mapped_column(
        ForeignKey(Recipe.id, ondelete="CASCADE"), primary_key=True
    )
    content: Mapped[dict[str, Any]] = mapped_column(JSONB)
    # Grows with every save, so that two open pages cannot overwrite each other.
    revision: Mapped[int] = mapped_column(server_default=text("1"))
    origin: Mapped[str]
    # Credits of an import. The editor cannot change them.
    source: Mapped[dict[str, Any] | None] = mapped_column(JSONB(none_as_null=True))
    # The version that this recipe adapts.
    parent_version_id: Mapped[UUID | None] = mapped_column(
        ForeignKey(RecipeVersion.id, ondelete="SET NULL"), index=True
    )
    status: Mapped[str] = mapped_column(server_default=text("'editing'"), index=True)
    submitted_version_id: Mapped[UUID | None] = mapped_column(
        ForeignKey(RecipeVersion.id), index=True
    )
    # Why the administrator sent it back.
    note: Mapped[str | None]
    media_id: Mapped[UUID | None] = mapped_column(ForeignKey(MediaAsset.id), index=True)
    updated_at: Mapped[datetime] = mapped_column(server_default=func.now())

    recipe: Mapped[Recipe] = relationship(lazy="joined", innerjoin=True)


class RecipeReview(Base):
    """One decision. Rows are only ever added."""

    __tablename__ = "recipe_reviews"
    __table_args__ = (
        CheckConstraint(
            "decision IN ('approved', 'returned', 'retracted', 'restored')", name="decision"
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("uuidv7()"))
    recipe_id: Mapped[UUID | None] = mapped_column(
        ForeignKey(Recipe.id, ondelete="SET NULL"), index=True
    )
    # Kept as text, because the decision outlives the recipe.
    title: Mapped[str]
    reviewer_id: Mapped[UUID | None] = mapped_column(
        ForeignKey(User.id, ondelete="SET NULL"), index=True
    )
    decision: Mapped[str]
    note: Mapped[str | None]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
