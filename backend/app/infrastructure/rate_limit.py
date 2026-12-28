"""Count attempts in Redis, over fixed time windows."""

import hashlib

from redis import Redis

from app.core.errors import ApiError


class RateLimiter:
    """Refuse an action that is repeated too often for the same subject."""

    def __init__(self, client: Redis, multiplier: int = 1) -> None:
        self._client = client
        self._multiplier = multiplier

    def hit(self, action: str, subject: str, limit: int, seconds: int) -> None:
        """Count one attempt. Raise once the limit of the window is passed."""
        # The subject can be an email address, so only its hash reaches Redis.
        key = f"rate:{action}:{hashlib.sha256(subject.encode()).hexdigest()[:32]}"
        with self._client.pipeline() as pipeline:
            pipeline.set(key, 0, ex=seconds, nx=True)
            pipeline.incr(key)
            pipeline.ttl(key)
            _, count, remaining = pipeline.execute()
        if count > limit * self._multiplier:
            raise ApiError(
                429,
                "rate_limited",
                "Too many attempts. Please wait a little.",
                headers={"Retry-After": str(max(remaining, 1))},
            )
