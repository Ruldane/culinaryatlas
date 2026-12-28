"""Worker entry point: `celery -A app.worker.main worker`."""

from app.core.config import Settings
from app.core.logging import configure_logging
from app.worker.celery_app import create_celery

settings = Settings()
configure_logging(settings.log_level)
celery = create_celery(settings)
