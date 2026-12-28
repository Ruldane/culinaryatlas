"""One run being done: its state and its time."""

from collections.abc import Callable
from decimal import Decimal
from time import monotonic
from typing import Any
from uuid import UUID

from pydantic import BaseModel
from sqlalchemy import update

from app.ai.orchestration.meter import LONGEST_CALL_SECONDS, Meter
from app.ai.orchestration.models import AiRun, RunStatus
from app.ai.providers.base import LanguageModel, ModelError, Task
from app.infrastructure.orm import SessionFactory

# The worker stops any work after 270 seconds. A run must end by itself before.
LONGEST_RUN_SECONDS = 200.0
SHORTEST_CALL_SECONDS = 15.0
# One to understand, one to write, one to correct.
MOST_CALLS = 3


class CanceledError(Exception):
    """The person stopped the run, or deleted the conversation."""


class Job:
    """What the steps of a run may do."""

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
        self._meter = Meter(factory, model, daily_budget, clock)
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
        """Ask the model once, within the calls and the time of a run."""
        seconds = min(LONGEST_CALL_SECONDS, self._end - self._clock())
        if self._calls >= MOST_CALLS or seconds < SHORTEST_CALL_SECONDS:
            raise ModelError("model_unavailable")
        self._calls += 1
        return self._meter.ask(task, data, seconds=seconds, run_id=self.run_id)
