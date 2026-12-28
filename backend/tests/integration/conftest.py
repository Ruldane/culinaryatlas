"""Real PostgreSQL and Redis, from compose.test.yaml only."""

import os
import subprocess
import sys
from collections.abc import Callable, Iterator
from pathlib import Path

import pytest
from pydantic import SecretStr
from sqlalchemy import Engine, create_engine, make_url, text

from app.core.config import Settings
from app.infrastructure.storage import FileStore

BACKEND = Path(__file__).resolve().parents[2]


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    for item in items:
        if Path(__file__).parent in item.path.parents:
            item.add_marker(pytest.mark.integration)


@pytest.fixture(scope="session")
def service_settings() -> Settings:
    database_url = os.environ["TEST_DATABASE_URL"]
    # These tests drop the schema, so they refuse any database that is not a test one.
    assert (make_url(database_url).database or "").endswith("_test")
    settings = Settings(
        app_env="test",
        app_base_url="http://testserver",
        database_url=database_url,
        redis_jobs_url=os.environ["TEST_REDIS_URL"],
        smtp_host="127.0.0.1",
        storage_url=os.environ["TEST_STORAGE_URL"],
        storage_access_key=SecretStr(os.environ["TEST_STORAGE_ACCESS_KEY"]),
        storage_secret_key=SecretStr(os.environ["TEST_STORAGE_SECRET_KEY"]),
    )
    FileStore(settings).prepare()
    return settings


@pytest.fixture
def service_environment(service_settings: Settings) -> dict[str, str]:
    """Environment of a child process that uses the test services."""
    return os.environ | {
        "APP_ENV": "test",
        "APP_BASE_URL": service_settings.app_base_url,
        "SMTP_HOST": service_settings.smtp_host,
        "STORAGE_URL": service_settings.storage_url,
        "STORAGE_ACCESS_KEY": service_settings.storage_access_key.get_secret_value(),
        "STORAGE_SECRET_KEY": service_settings.storage_secret_key.get_secret_value(),
        "DATABASE_URL": service_settings.database_url.get_secret_value(),
        "REDIS_JOBS_URL": service_settings.redis_jobs_url.get_secret_value(),
    }


@pytest.fixture
def empty_database(service_settings: Settings) -> Iterator[Engine]:
    engine = create_engine(service_settings.database_url.get_secret_value())
    with engine.begin() as connection:
        connection.execute(text("DROP SCHEMA public CASCADE"))
        connection.execute(text("CREATE SCHEMA public"))
    yield engine
    engine.dispose()


@pytest.fixture
def start_alembic(service_environment: dict[str, str]) -> Callable[..., subprocess.Popen[str]]:
    def start(*arguments: str) -> subprocess.Popen[str]:
        return subprocess.Popen(  # noqa: S603
            [sys.executable, "-m", "alembic", *arguments],
            cwd=BACKEND,
            env=service_environment,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )

    return start
