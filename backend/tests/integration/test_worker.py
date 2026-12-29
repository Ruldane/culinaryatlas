"""A job goes through real Redis to a real worker process and back."""

import subprocess
import sys
import time
from collections.abc import Iterator

import pytest

from app.core.config import Settings
from app.worker.celery_app import create_celery
from app.worker.heartbeat import ALIVE
from tests.integration.conftest import BACKEND


@pytest.fixture
def worker(service_environment: dict[str, str]) -> Iterator[None]:
    ALIVE.unlink(missing_ok=True)
    command = [sys.executable, "-m", "celery", "-A", "app.worker.main", "worker", "--pool", "solo"]
    process = subprocess.Popen(  # noqa: S603
        command, cwd=BACKEND, env=service_environment, stderr=subprocess.DEVNULL
    )
    # The start is slow when all the checks share the computer. It is not what we measure.
    deadline = time.monotonic() + 120
    while not ALIVE.exists() and process.poll() is None and time.monotonic() < deadline:
        time.sleep(0.2)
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


@pytest.mark.usefixtures("worker")
def test_the_worker_shows_that_it_lives() -> None:
    """Compose looks at the age of this file."""
    assert ALIVE.exists(), "the worker never beat"
    first = ALIVE.stat().st_mtime_ns
    time.sleep(5)

    assert ALIVE.stat().st_mtime_ns > first
