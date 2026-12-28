"""The external services of a process, opened together and closed together."""

from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass

from app.core.config import Settings
from app.core.readiness import Check
from app.infrastructure.database import create_database_engine, ping_database
from app.infrastructure.orm import SessionFactory, create_session_factory
from app.infrastructure.queue import create_queue_client, ping_queue
from app.infrastructure.rate_limit import RateLimiter


@dataclass(frozen=True)
class Services:
    """What the API and the worker use. `checks` tells whether each one answers."""

    sessions: SessionFactory
    rate_limiter: RateLimiter
    checks: dict[str, Check]


@contextmanager
def open_services(settings: Settings) -> Iterator[Services]:
    """Open the connection pools. No connection is made before the first use."""
    engine = create_database_engine(settings)
    redis = create_queue_client(settings)
    try:
        yield Services(
            sessions=create_session_factory(engine),
            rate_limiter=RateLimiter(redis, settings.rate_limit_multiplier),
            checks={"database": lambda: ping_database(engine), "queue": lambda: ping_queue(redis)},
        )
    finally:
        redis.close()
        engine.dispose()
