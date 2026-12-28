"""Jobs of the worker. Each one delegates to an application service."""

from typing import Any

from celery import Celery

from app.core.config import Settings
from app.core.readiness import check_readiness
from app.infrastructure.dependencies import open_dependency_checks


def register_tasks(celery: Celery, settings: Settings) -> None:
    """Attach the jobs to a Celery application."""

    # Not shared: Celery would otherwise copy the job, with these settings, to every other app.
    @celery.task(name="system.check_dependencies", shared=False)
    def check_dependencies() -> dict[str, Any]:
        """Report what the worker itself can reach, which may differ from the API."""
        with open_dependency_checks(settings) as checks:
            return check_readiness(checks).model_dump()
