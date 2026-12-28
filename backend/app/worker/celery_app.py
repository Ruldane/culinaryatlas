"""Celery configuration, shared by the worker and by the code that sends jobs."""

from celery import Celery

from app.core.config import Settings
from app.worker.tasks import register_tasks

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
    )
    register_tasks(celery, settings)
    return celery
