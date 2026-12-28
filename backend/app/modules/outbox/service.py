"""Add work to the outbox, and do the work that waits there."""

import logging
from collections.abc import Callable, Mapping
from datetime import timedelta
from time import monotonic
from typing import Any

from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from app.infrastructure.orm import SessionFactory
from app.modules.outbox.models import OutboxEvent

logger = logging.getLogger(__name__)

Handler = Callable[[dict[str, Any]], None]

MAX_ATTEMPTS = 8
BATCH = 100
# After this delay no new work starts, so that a job ends before the time limit of the worker.
LONGEST_RUN_SECONDS = 60.0
# Longer than any handler. If the worker dies, another one takes the work after this delay.
LEASE = timedelta(minutes=5)
FIRST_DELAY = timedelta(seconds=15)

HAS_WORK = "outbox_has_work"


class TryLaterError(Exception):
    """Another service cannot answer now. All the work of this kind waits before it asks again."""

    def __init__(self, message: str, *, seconds: int = 60) -> None:
        super().__init__(message)
        self.seconds = seconds


def enqueue(db: Session, kind: str, payload: dict[str, Any]) -> None:
    """Ask for work in the current transaction. It exists only if the change is committed."""
    db.add(OutboxEvent(kind=kind, payload=payload))
    db.info[HAS_WORK] = True


def process_outbox(factory: SessionFactory, handlers: Mapping[str, Handler]) -> int:
    """Do the waiting work and return how many items were tried."""
    tried = 0
    end = monotonic() + LONGEST_RUN_SECONDS
    while tried < BATCH and monotonic() < end and _process_next(factory, handlers):
        tried += 1
    return tried


def _process_next(factory: SessionFactory, handlers: Mapping[str, Handler]) -> bool:
    # Claimed and committed first: no transaction stays open while an email is sent.
    with factory.begin() as db:
        event = db.scalar(
            select(OutboxEvent)
            .where(OutboxEvent.failed_at.is_(None), OutboxEvent.available_at <= func.now())
            .order_by(OutboxEvent.available_at, OutboxEvent.id)
            .limit(1)
            .with_for_update(skip_locked=True)
        )
        if event is None:
            return False
        event.attempts += 1
        event.available_at = func.now() + LEASE
        event_id, kind, payload, attempts = event.id, event.kind, event.payload, event.attempts

    error: Exception | None = None
    try:
        handlers[kind](payload)
    except Exception as caught:
        # Only the type: the text of an error can hold an address or a link.
        logger.warning("Outbox work %s failed (%s)", kind, type(caught).__name__)
        error = caught

    with factory.begin() as db:
        event = db.get_one(OutboxEvent, event_id)
        if error is None:
            db.delete(event)
        else:
            event.last_error = type(error).__name__
            event.available_at = func.now() + FIRST_DELAY * 2 ** (attempts - 1)
            if attempts >= MAX_ATTEMPTS:
                logger.error("Outbox work %s is set aside after %d attempts", kind, attempts)
                event.failed_at = func.now()
            if isinstance(error, TryLaterError):
                db.flush()
                earliest = func.now() + timedelta(seconds=error.seconds)
                same = OutboxEvent.kind == kind, OutboxEvent.available_at < earliest
                db.execute(update(OutboxEvent).where(*same).values(available_at=earliest))
    return True
