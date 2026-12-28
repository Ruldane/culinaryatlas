"""The external services of a process, opened together and closed together."""

from collections.abc import Iterator
from contextlib import contextmanager

from app.core.config import Settings
from app.core.readiness import Check
from app.infrastructure.database import create_database_engine, ping_database
from app.infrastructure.queue import create_queue_client, ping_queue


@contextmanager
def open_dependency_checks(settings: Settings) -> Iterator[dict[str, Check]]:
    """Yield one check per service. The API and the worker use the same ones."""
    engine = create_database_engine(settings)
    queue = create_queue_client(settings)
    try:
        yield {"database": lambda: ping_database(engine), "queue": lambda: ping_queue(queue)}
    finally:
        queue.close()
        engine.dispose()
