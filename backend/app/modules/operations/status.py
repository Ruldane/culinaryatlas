"""One look at the site: what waits, what failed, what it costs."""

from collections.abc import Callable
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Any, Literal

from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.ai.orchestration.models import AiCall
from app.ai.retrieval.models import RetrievalChunk
from app.modules.accounts.models import User
from app.modules.catalog.models import Recipe
from app.modules.moderation.models import Appeal, Report
from app.modules.outbox.models import OutboxEvent
from app.modules.studio.models import DraftStatus, RecipeDraft

DAY = timedelta(days=1)
# The worker looks every ten seconds. After this delay it is stopped, or drowning.
LATE = timedelta(minutes=10)
FAILURES_SHOWN = 10

Problem = Literal["work_late", "work_failed", "ai_budget_spent", "ai_failing", "vectors_missing"]


class Failure(BaseModel):
    """Work that was tried eight times. Its content is not shown."""

    kind: str
    error: str | None
    failed_at: datetime


class SiteStatus(BaseModel):
    """The state of the site now. `problems` is empty when nothing needs a person."""

    problems: list[Problem]
    work_waiting: int
    work_failed: int
    failures: list[Failure]
    ai_calls: int = Field(description="Calls to the model in the last 24 hours.")
    ai_calls_failed: int
    ai_spent: Decimal = Field(description="Dollars in the last 24 hours.")
    ai_budget: Decimal
    people: int
    recipes: int
    recipes_without_vectors: int
    reviews_waiting: int
    reports_waiting: int
    appeals_waiting: int


def read_status(db: Session, ai_budget: Decimal, *, searches_by_meaning: bool) -> SiteStatus:
    """Count everything. No words of anybody are read."""
    waiting = OutboxEvent.failed_at.is_(None)
    late = waiting, OutboxEvent.available_at < func.now() - LATE
    called = AiCall.created_at > func.now() - DAY
    count = _counter(db)
    failures = db.scalars(
        select(OutboxEvent)
        .where(OutboxEvent.failed_at.is_not(None))
        .order_by(OutboxEvent.failed_at.desc())
        .limit(FAILURES_SHOWN)
    ).all()
    micros = db.scalar(select(func.coalesce(func.sum(AiCall.cost_micros), 0)).where(called)) or 0
    spent = Decimal(micros) / 1_000_000
    calls = count(AiCall, called)
    calls_failed = count(AiCall, called, AiCall.outcome != "answered")
    # A new recipe waits a few seconds for its vectors. Ten minutes later it is a problem.
    has_vectors = Recipe.published_version_id.in_(select(RetrievalChunk.version_id))
    public = Recipe.published_version_id.is_not(None)
    without = count(Recipe, public, ~has_vectors) if searches_by_meaning else 0
    old = Recipe.published_at < func.now() - LATE
    found: dict[Problem, bool] = {
        "work_late": count(OutboxEvent, *late) > 0,
        "work_failed": bool(failures),
        "ai_budget_spent": 0 < ai_budget <= spent,
        "ai_failing": calls_failed >= 5 and calls_failed * 2 > calls,
        "vectors_missing": without > 0 and count(Recipe, public, old, ~has_vectors) > 0,
    }
    return SiteStatus(
        problems=[name for name, present in found.items() if present],
        work_waiting=count(OutboxEvent, waiting),
        work_failed=count(OutboxEvent, ~waiting),
        failures=[
            Failure(kind=row.kind, error=row.last_error, failed_at=row.failed_at)
            for row in failures
            if row.failed_at
        ],
        ai_calls=calls,
        ai_calls_failed=calls_failed,
        ai_spent=spent,
        ai_budget=ai_budget,
        people=count(User, User.status == "active"),
        recipes=count(Recipe, public, Recipe.retracted_at.is_(None)),
        recipes_without_vectors=without,
        reviews_waiting=count(RecipeDraft, RecipeDraft.status == DraftStatus.SUBMITTED),
        reports_waiting=count(Report, Report.closed_at.is_(None)),
        appeals_waiting=count(Appeal, Appeal.closed_at.is_(None)),
    )


def _counter(db: Session) -> Callable[..., int]:
    def count(model: Any, *conditions: Any) -> int:  # noqa: ANN401
        return db.scalar(select(func.count()).select_from(model).where(*conditions)) or 0

    return count
