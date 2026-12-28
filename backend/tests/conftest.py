"""Shared fixtures. No test reads a developer's .env file."""

from collections.abc import Iterator

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app

UNREACHABLE = {
    "database_url": "postgresql+psycopg://nobody:nothing@127.0.0.1:1/none",
    "redis_jobs_url": "redis://127.0.0.1:1/0",
    "app_base_url": "http://testserver",
    "smtp_host": "127.0.0.1",
    "storage_url": "http://127.0.0.1:1",
    "storage_access_key": "nobody",
    "storage_secret_key": "nothing",
}


@pytest.fixture
def offline_settings() -> Settings:
    """Point at closed ports, so that a unit test can never touch a real service."""
    return Settings(app_env="test", dependency_timeout_seconds=1, **UNREACHABLE)


@pytest.fixture
def app(offline_settings: Settings) -> FastAPI:
    return create_app(offline_settings)


@pytest.fixture
def client(app: FastAPI) -> Iterator[TestClient]:
    with TestClient(app, raise_server_exceptions=False) as test_client:
        yield test_client
