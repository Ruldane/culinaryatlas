"""The only way to a model: every call is checked against the budget, and counted."""

from collections.abc import Callable
from datetime import timedelta
from decimal import Decimal
from time import monotonic
from typing import Any
from uuid import UUID

from pydantic import BaseModel
from sqlalchemy import func, select

from app.ai.orchestration.models import AiCall, AiRun
from app.ai.prompts import read_prompt
from app.ai.providers.base import LanguageModel, ModelError, Reply, Task, Usage
from app.ai.providers.prices import cost_micros
from app.infrastructure.orm import SessionFactory

LONGEST_CALL_SECONDS = 120.0
# Searching takes longer than writing. Still shorter than the limit of the worker.
LONGEST_SEARCH_SECONDS = 180.0


class Meter:
    """Asks the model. No transaction stays open while it answers."""

    def __init__(
        self,
        factory: SessionFactory,
        model: LanguageModel | None,
        daily_budget: Decimal,
        clock: Callable[[], float] = monotonic,
    ) -> None:
        self._factory = factory
        self._model = model
        self._budget_micros = int(daily_budget * 1_000_000)
        self._clock = clock

    def ask[Output: BaseModel](
        self,
        task: Task[Output],
        data: dict[str, Any],
        *,
        seconds: float = LONGEST_CALL_SECONDS,
        image: bytes | None = None,
        run_id: UUID | None = None,
    ) -> Output:
        """Ask once, and return the answer."""
        return self._send(task, data, seconds, image, run_id).output

    def search[Output: BaseModel](self, task: Task[Output], data: dict[str, Any]) -> Reply[Output]:
        """Ask a task that may search the web. The reply holds the pages that it saw."""
        return self._send(task, data, LONGEST_SEARCH_SECONDS, None, None)

    def _send[Output: BaseModel](
        self,
        task: Task[Output],
        data: dict[str, Any],
        seconds: float,
        image: bytes | None,
        run_id: UUID | None,
    ) -> Reply[Output]:
        # A call that fails is counted too, because it can be paid.
        if self._model is None:
            raise ModelError("model_off")
        self._check_budget()
        start = self._clock()
        try:
            reply = self._model.answer(task, data, seconds, image)
        except ModelError as error:
            usage = error.usage or Usage(self._model.name)
            self._record(run_id, task.name, error.code, usage, start)
            raise
        self._record(run_id, task.name, "answered", reply.usage, start)
        return reply

    def _check_budget(self) -> None:
        with self._factory() as db:
            day = AiCall.created_at > func.now() - timedelta(days=1)
            spent = db.scalar(select(func.coalesce(func.sum(AiCall.cost_micros), 0)).where(day))
        if (spent or 0) >= self._budget_micros:
            raise ModelError("budget_spent")

    def _record(
        self, run_id: UUID | None, task: str, outcome: str, usage: Usage, start: float
    ) -> None:
        cached = usage.cache_read_tokens + usage.cache_write_tokens
        with self._factory.begin() as db:
            db.add(
                AiCall(
                    # The conversation may have been deleted in the meantime.
                    run_id=db.scalar(select(AiRun.id).where(AiRun.id == run_id)),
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
