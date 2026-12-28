"""FastAPI entry point: `uvicorn app.main:create_app --factory`."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api import health
from app.core.config import Settings
from app.core.errors import install_error_handlers
from app.core.logging import configure_logging
from app.core.request_id import RequestIdMiddleware
from app.infrastructure.dependencies import open_dependency_checks


def create_app(settings: Settings | None = None) -> FastAPI:
    """Build the application. Tests pass their own settings."""
    settings = settings or Settings()
    if settings.app_env != "test":
        configure_logging(settings.log_level)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        with open_dependency_checks(settings) as checks:
            app.state.dependency_checks = checks
            yield

    app = FastAPI(title="Culinary platform API", version="0.1.0", lifespan=lifespan)
    install_error_handlers(app)
    # Added last, so it wraps everything else and errors can use the request ID.
    app.add_middleware(RequestIdMiddleware)
    app.include_router(health.router)
    return app
