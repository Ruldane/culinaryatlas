"""Do the waiting runs, in the worker."""

import logging
from decimal import Decimal
from typing import Any
from uuid import UUID

from sqlalchemy import func, select, update

from app.ai.orchestration.flow import Request, adapt, ask
from app.ai.orchestration.job import CanceledError, Job
from app.ai.orchestration.models import AiRun, RunKind, RunStatus
from app.ai.orchestration.service import RUN
from app.ai.providers.base import LanguageModel, ModelError
from app.ai.schemas.results import RunResult
from app.infrastructure.embeddings import Embedder
from app.infrastructure.orm import SessionFactory
from app.modules.household.preferences import read_preferences
from app.modules.outbox.service import Handler

logger = logging.getLogger(__name__)

EARLIER = 4


class AssistantWork:
    """Never raises for a run: a second attempt would be paid a second time."""

    def __init__(
        self,
        factory: SessionFactory,
        embedder: Embedder | None,
        model: LanguageModel | None,
        daily_budget: Decimal,
    ) -> None:
        self._factory = factory
        self._embedder = embedder
        self._model = model
        self._budget = daily_budget

    def handlers(self) -> dict[str, Handler]:
        """Return the work by kind."""
        return {RUN: self._run}

    def _run(self, payload: dict[str, Any]) -> None:
        run_id = UUID(payload["run_id"])
        claimed = self._claim(run_id)
        if claimed is None:
            return
        kind, may_write, request = claimed
        job = Job(self._factory, run_id, self._model if may_write else None, self._budget)
        try:
            is_question = kind == RunKind.ASK
            result = ask(job, self._embedder, request) if is_question else adapt(job, request)
        except CanceledError:
            return
        except ModelError as error:
            self._finish(run_id, RunStatus.FAILED, error=error.code)
        except Exception as error:
            # Only the type: the text of an error can hold the words of the person.
            logger.error("A run of the assistant failed (%s)", type(error).__name__)
            self._finish(run_id, RunStatus.FAILED, error="interrupted")
        else:
            self._finish(run_id, RunStatus.SUCCEEDED, result=result)

    def _claim(self, run_id: UUID) -> tuple[str, bool, Request] | None:
        with self._factory.begin() as db:
            run = db.scalar(select(AiRun).where(AiRun.id == run_id).with_for_update())
            if run is None:
                return None
            if run.status == RunStatus.RUNNING:
                # The worker died in the middle. What was asked may already be paid.
                run.status, run.error = RunStatus.FAILED, "interrupted"
                run.finished_at = func.now()
            if run.status != RunStatus.QUEUED:
                return None
            run.status = RunStatus.RUNNING
            earlier = select(AiRun.question).where(
                AiRun.thread_id == run.thread_id, AiRun.id < run.id, AiRun.kind == RunKind.ASK
            )
            latest = db.scalars(earlier.order_by(AiRun.id.desc()).limit(EARLIER)).all()
            request = Request(
                question=run.question,
                earlier=list(reversed(latest)),
                preferences=read_preferences(db, run.user_id),
                parent_version_id=run.parent_version_id,
                **run.options,
            )
            return run.kind, run.may_write, request

    def _finish(
        self,
        run_id: UUID,
        status: RunStatus,
        *,
        result: RunResult | None = None,
        error: str | None = None,
    ) -> None:
        stored = result.model_dump(mode="json") if result else None
        with self._factory.begin() as db:
            db.execute(
                update(AiRun)
                # A run that was canceled in the meantime stays canceled.
                .where(AiRun.id == run_id, AiRun.status == RunStatus.RUNNING)
                .values(
                    status=status, stage=None, result=stored, error=error, finished_at=func.now()
                )
            )
