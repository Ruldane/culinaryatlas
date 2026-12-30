"""Tables of the conversations. Only their owner reads them."""

from datetime import datetime
from enum import StrEnum
from typing import Any
from uuid import UUID

from sqlalchemy import BigInteger, CheckConstraint, ForeignKey, UniqueConstraint, func, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.orm import Base
from app.modules.accounts.models import User
from app.modules.catalog.models import Recipe, RecipeVersion


class RunStatus(StrEnum):
    """Where a run is. The last three never change again."""

    QUEUED = "queued"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELED = "canceled"


ACTIVE = (RunStatus.QUEUED, RunStatus.RUNNING)


class RunKind(StrEnum):
    """What was asked."""

    ASK = "ask"
    ADAPT = "adapt"


class AssistantThread(Base):
    """A conversation."""

    __tablename__ = "assistant_threads"

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("uuidv7()"))
    user_id: Mapped[UUID] = mapped_column(ForeignKey(User.id, ondelete="CASCADE"), index=True)
    title: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(server_default=func.now())


class AiRun(Base):
    """One request and its result."""

    __tablename__ = "ai_runs"
    __table_args__ = (
        CheckConstraint("kind IN ('ask', 'adapt')", name="kind"),
        CheckConstraint(
            "status IN ('queued', 'running', 'succeeded', 'failed', 'canceled')", name="status"
        ),
        UniqueConstraint("user_id", "request_key"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("uuidv7()"))
    thread_id: Mapped[UUID] = mapped_column(
        ForeignKey(AssistantThread.id, ondelete="CASCADE"), index=True
    )
    user_id: Mapped[UUID] = mapped_column(ForeignKey(User.id, ondelete="CASCADE"))
    # The same key twice is the same request, sent again by a hesitant network.
    request_key: Mapped[UUID]
    kind: Mapped[str]
    question: Mapped[str]
    options: Mapped[dict[str, Any]] = mapped_column(JSONB)
    parent_version_id: Mapped[UUID | None] = mapped_column(
        ForeignKey(RecipeVersion.id, ondelete="SET NULL"), index=True
    )
    # Whether a model may answer this person. Decided when the request arrives.
    may_write: Mapped[bool]
    status: Mapped[str] = mapped_column(server_default=text("'queued'"))
    stage: Mapped[str | None]
    result: Mapped[dict[str, Any] | None] = mapped_column(JSONB(none_as_null=True))
    error: Mapped[str | None]
    saved_recipe_id: Mapped[UUID | None] = mapped_column(
        ForeignKey(Recipe.id, ondelete="SET NULL"), index=True
    )
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    finished_at: Mapped[datetime | None]


class AiCall(Base):
    """What one call to a model cost. It holds no text, and outlives the conversation."""

    __tablename__ = "ai_calls"

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("uuidv7()"))
    run_id: Mapped[UUID | None] = mapped_column(
        ForeignKey(AiRun.id, ondelete="SET NULL"), index=True
    )
    task: Mapped[str]
    model: Mapped[str]
    prompt_version: Mapped[str]
    outcome: Mapped[str]
    input_tokens: Mapped[int]
    output_tokens: Mapped[int]
    cost_micros: Mapped[int] = mapped_column(BigInteger)
    latency_ms: Mapped[int]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now(), index=True)
