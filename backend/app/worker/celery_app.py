"""Celery configuration, shared by the worker and by the code that sends jobs."""

from collections.abc import Callable

from celery import Celery

from app.core.config import Settings
from app.worker.tasks import (
    ANNOUNCE,
    COUNT_VOTES,
    DISPATCH_OUTBOX,
    FORGET,
    PURGE_ACCOUNTS,
    PURGE_MEDIA,
    REMIND,
    register_tasks,
)

SOFT_LIMIT_SECONDS = 270
HARD_LIMIT_SECONDS = 300


def create_celery(settings: Settings) -> Celery:
    """Build the Celery application."""
    url = settings.redis_jobs_url.get_secret_value()
    celery = Celery("culinary", broker=url, backend=url)
    celery.conf.update(
        # Pickle would let anyone who can write to Redis run code in the worker.
        accept_content=["json"],
        task_serializer="json",
        result_serializer="json",
        result_expires=3600,
        # A job is acknowledged once done, so it runs again if the worker dies.
        # Every job must therefore be safe to run twice.
        task_acks_late=True,
        task_reject_on_worker_lost=True,
        worker_prefetch_multiplier=1,
        task_soft_time_limit=SOFT_LIMIT_SECONDS,
        task_time_limit=HARD_LIMIT_SECONDS,
        broker_transport_options={"visibility_timeout": HARD_LIMIT_SECONDS * 2},
        broker_connection_retry_on_startup=True,
        worker_hijack_root_logger=False,
        # `expires` keeps a stopped worker from finding a long queue of the same job.
        beat_schedule={
            "outbox": {"task": DISPATCH_OUTBOX, "schedule": 10, "options": {"expires": 10}},
            "accounts": {"task": PURGE_ACCOUNTS, "schedule": 3600, "options": {"expires": 3600}},
            "media": {"task": PURGE_MEDIA, "schedule": 3600, "options": {"expires": 3600}},
            "forget": {"task": FORGET, "schedule": 3600, "options": {"expires": 3600}},
            "reminders": {"task": REMIND, "schedule": 1800, "options": {"expires": 1800}},
            "votes": {"task": COUNT_VOTES, "schedule": 60, "options": {"expires": 60}},
            "capsules": {"task": ANNOUNCE, "schedule": 3600, "options": {"expires": 3600}},
        },
    )
    register_tasks(celery, settings)
    return celery


def create_waker(celery: Celery) -> Callable[[], None]:
    """Return a function that asks the worker to look at the outbox now."""

    def wake() -> None:
        # Tried once: a person is waiting for the answer of the API.
        celery.send_task(DISPATCH_OUTBOX, retry=False, expires=10)

    return wake
