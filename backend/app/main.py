"""FastAPI entry point: `uvicorn app.main:create_app --factory`."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api import health
from app.api.v1.router import router as v1_router
from app.core.config import Settings
from app.core.errors import install_error_handlers
from app.core.logging import configure_logging
from app.core.request_id import RequestIdMiddleware
from app.infrastructure.dependencies import open_services
from app.worker.celery_app import create_celery, create_waker


def create_app(settings: Settings | None = None) -> FastAPI:
    """Build the application. Tests pass their own settings."""
    settings = settings or Settings()
    if settings.app_env != "test":
        configure_logging(settings.log_level)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        with open_services(settings) as services:
            app.state.dependency_checks = services.checks
            app.state.session_factory = services.sessions
            app.state.rate_limiter = services.rate_limiter
            app.state.store = services.store
            yield

    app = FastAPI(title="Culinary platform API", version="0.1.0", lifespan=lifespan)
    app.state.settings = settings
    app.state.wake_worker = create_waker(create_celery(settings))
    install_error_handlers(app)
    # Added last, so it wraps everything else and errors can use the request ID.
    app.add_middleware(RequestIdMiddleware)
    app.include_router(health.router)
    app.include_router(v1_router)
    return app
