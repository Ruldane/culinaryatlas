"""Let Docker see that the worker lives, without starting Celery again to ask."""

import tempfile
from pathlib import Path

from celery.signals import heartbeat_sent

# Compose looks at the age of this file. It stops changing when the queue is lost.
ALIVE = Path(tempfile.gettempdir()) / "worker-alive"


def beat(**_: object) -> None:
    """Celery calls this every two seconds."""
    ALIVE.touch()


def show_heartbeat() -> None:
    """Start with the worker."""
    heartbeat_sent.connect(beat)
