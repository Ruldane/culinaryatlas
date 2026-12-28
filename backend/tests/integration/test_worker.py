"""A job goes through real Redis to a real worker process and back."""

import subprocess
import sys
from collections.abc import Iterator

import pytest

from app.core.config import Settings
from app.worker.celery_app import create_celery
from tests.integration.conftest import BACKEND


@pytest.fixture
def worker(service_environment: dict[str, str]) -> Iterator[None]:
    command = [sys.executable, "-m", "celery", "-A", "app.worker.main", "worker", "--pool", "solo"]
    process = subprocess.Popen(  # noqa: S603
        command, cwd=BACKEND, env=service_environment, stderr=subprocess.DEVNULL
    )
    yield
    process.terminate()
    process.wait(timeout=20)


@pytest.mark.usefixtures("worker")
def test_worker_runs_a_job_and_reports_its_dependencies(service_settings: Settings) -> None:
    celery = create_celery(service_settings)

    result = celery.send_task("system.check_dependencies").get(timeout=30)

    assert result == {
        "ready": True,
        "checks": {"database": "ok", "queue": "ok", "storage": "ok"},
    }
