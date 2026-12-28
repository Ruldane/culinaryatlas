"""Redis connection of the job queue."""

from redis import Redis

from app.core.config import Settings


def create_queue_client(settings: Settings) -> Redis:
    """Create the client. No connection is opened before the first command."""
    timeout = settings.dependency_timeout_seconds
    return Redis.from_url(
        settings.redis_jobs_url.get_secret_value(),
        socket_connect_timeout=timeout,
        socket_timeout=timeout,
    )


def ping_queue(client: Redis) -> None:
    """Raise when Redis does not answer."""
    client.ping()
