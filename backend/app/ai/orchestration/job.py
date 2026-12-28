"""One run being done: its state, its time and its budget."""

from collections.abc import Callable
from datetime import timedelta
from decimal import Decimal
from time import monotonic
from typing import Any
from uuid import UUID

from pydantic import BaseModel
from sqlalchemy import func, select, update

from app.ai.orchestration.models import AiCall, AiRun, RunStatus
from app.ai.prompts import read_prompt
from app.ai.providers.base import LanguageModel, ModelError, Reply, Task, Usage
from app.ai.providers.prices import cost_micros
from app.infrastructure.orm import SessionFactory

# The worker stops any work after 270 seconds. A run must end by itself before.
LONGEST_RUN_SECONDS = 200.0
LONGEST_CALL_SECONDS = 120.0
SHORTEST_CALL_SECONDS = 15.0
# One to understand, one to write, one to correct.
MOST_CALLS = 3


class CanceledError(Exception):
    """The person stopped the run, or deleted the conversation."""


class Job:
    """What the steps of a run may do. No transaction stays open while a model answers."""

    def __init__(
        self,
        factory: SessionFactory,
        run_id: UUID,
        model: LanguageModel | None,
        daily_budget: Decimal,
        clock: Callable[[], float] = monotonic,
    ) -> None:
        self.factory = factory
        self.run_id = run_id
        self._model = model
        self._budget_micros = int(daily_budget * 1_000_000)
        self._clock = clock
        self._end = clock() + LONGEST_RUN_SECONDS
        self._calls = 0

    def enter(self, stage: str) -> None:
        """Tell the person what is being done, and stop if they no longer want it."""
        with self.factory.begin() as db:
            changed = db.scalar(
                update(AiRun)
                .where(AiRun.id == self.run_id, AiRun.status == RunStatus.RUNNING)
                .values(stage=stage)
                .returning(AiRun.id)
            )
        if changed is None:
            raise CanceledError

    def ask[Output: BaseModel](self, task: Task[Output], data: dict[str, Any]) -> Output:
        """Ask the model once. Every call is counted, those that fail included."""
        if self._model is None:
            raise ModelError("model_off")
        seconds = min(LONGEST_CALL_SECONDS, self._end - self._clock())
        if self._calls >= MOST_CALLS or seconds < SHORTEST_CALL_SECONDS:
            raise ModelError("model_unavailable")
        self._check_budget()
        self._calls += 1
        start = self._clock()
        try:
            reply: Reply[Output] = self._model.answer(task, data, seconds)
        except ModelError as error:
            self._record(task.name, error.code, error.usage or Usage(self._model.name), start)
            raise
        self._record(task.name, "answered", reply.usage, start)
        return reply.output

    def _check_budget(self) -> None:
        with self.factory() as db:
            day = AiCall.created_at > func.now() - timedelta(days=1)
            spent = db.scalar(select(func.coalesce(func.sum(AiCall.cost_micros), 0)).where(day))
        if (spent or 0) >= self._budget_micros:
            raise ModelError("budget_spent")

    def _record(self, task: str, outcome: str, usage: Usage, start: float) -> None:
        cached = usage.cache_read_tokens + usage.cache_write_tokens
        with self.factory.begin() as db:
            db.add(
                AiCall(
                    # The conversation may have been deleted in the meantime.
                    run_id=db.scalar(select(AiRun.id).where(AiRun.id == self.run_id)),
                    task=task,
                    model=usage.model,
                    prompt_version=read_prompt(task).version,
                    outcome=outcome,
                    input_tokens=usage.input_tokens + cached,
                    output_tokens=usage.output_tokens,
                    cost_micros=cost_micros(usage),
                    latency_ms=round((self._clock() - start) * 1000),
                )
            )
