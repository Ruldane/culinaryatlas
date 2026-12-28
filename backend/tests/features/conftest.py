"""Features through HTTP, with a real PostgreSQL and Redis from compose.test.yaml.

They use their own database, because the migration tests drop the schema of theirs.
"""

import os
import subprocess
import sys
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import SecretStr
from redis import Redis
from sqlalchemy import Engine, create_engine, make_url, text
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings
from app.infrastructure.storage import FileStore
from app.main import create_app
from tests.features.browser import Browser
from tests.features.catalog.recipes import add_recipe  # noqa: F401
from tests.features.mailbox import Mailbox
from tests.features.people import form, invite, join  # noqa: F401

BACKEND = Path(__file__).resolve().parents[2]
# With "pytest -n", every worker has its own data: gw0, gw1...
WORKER = os.environ.get("PYTEST_XDIST_WORKER", "gw0")
DATABASE = f"culinary_features_{WORKER}_test"
ORIGIN = "http://testserver"


@pytest.fixture(scope="session")
def feature_settings() -> Settings:
    server = make_url(os.environ["TEST_DATABASE_URL"])
    admin = create_engine(server, isolation_level="AUTOCOMMIT")
    with admin.connect() as connection:
        connection.execute(text(f"DROP DATABASE IF EXISTS {DATABASE} WITH (FORCE)"))
        connection.execute(text(f"CREATE DATABASE {DATABASE}"))
    admin.dispose()
    redis_url = make_url(os.environ["TEST_REDIS_URL"]).set(database=str(2 + int(WORKER[2:])))
    settings = Settings(
        app_env="test",
        app_base_url=ORIGIN,
        database_url=server.set(database=DATABASE).render_as_string(hide_password=False),
        redis_jobs_url=redis_url.render_as_string(hide_password=False),
        smtp_host="127.0.0.1",
        smtp_port=1,
        storage_url=os.environ["TEST_STORAGE_URL"],
        storage_access_key=SecretStr(os.environ["TEST_STORAGE_ACCESS_KEY"]),
        storage_secret_key=SecretStr(os.environ["TEST_STORAGE_SECRET_KEY"]),
        storage_bucket=f"features-{WORKER}",
        anthropic_api_key=SecretStr("fake"),
        ai_open_to="everyone",
        # Has its own tests. The others use administrators without a phone.
        admin_second_factor=False,
    )
    environment = os.environ | {
        "APP_ENV": "test",
        "APP_BASE_URL": ORIGIN,
        "DATABASE_URL": settings.database_url.get_secret_value(),
        "REDIS_JOBS_URL": settings.redis_jobs_url.get_secret_value(),
        "SMTP_HOST": "127.0.0.1",
        "STORAGE_URL": settings.storage_url,
        "STORAGE_ACCESS_KEY": settings.storage_access_key.get_secret_value(),
        "STORAGE_SECRET_KEY": settings.storage_secret_key.get_secret_value(),
    }
    command = [sys.executable, "-m", "alembic", "upgrade", "head"]
    subprocess.run(command, cwd=BACKEND, env=environment, check=True)  # noqa: S603
    FileStore(settings).prepare()
    return settings


@pytest.fixture(scope="session")
def engine(feature_settings: Settings) -> Iterator[Engine]:
    engine = create_engine(feature_settings.database_url.get_secret_value())
    yield engine
    engine.dispose()


@pytest.fixture(scope="session")
def running_app(feature_settings: Settings) -> Iterator[FastAPI]:
    app = create_app(feature_settings)
    with TestClient(app):
        yield app


@pytest.fixture(autouse=True)
def clean_services(engine: Engine, feature_settings: Settings) -> None:
    """Every test starts without data and without spent rate limits."""
    with engine.begin() as connection:
        tables = connection.scalars(
            text(
                "SELECT string_agg(quote_ident(tablename), ', ') FROM pg_tables "
                "WHERE schemaname = 'public' AND tablename NOT IN ('alembic_version', 'countries')"
            )
        ).one()
        connection.execute(text(f"TRUNCATE {tables} RESTART IDENTITY CASCADE"))
    with Redis.from_url(feature_settings.redis_jobs_url.get_secret_value()) as client:
        client.flushdb()


@pytest.fixture
def factory(engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(engine, expire_on_commit=False)


@pytest.fixture
def db(factory: sessionmaker[Session]) -> Iterator[Session]:
    """Look at the database, or prepare it. Commit what the API must see."""
    with factory() as session:
        yield session


@pytest.fixture
def new_browser(running_app: FastAPI) -> Callable[[], Browser]:
    """Each browser has its own cookies."""
    return lambda: Browser(TestClient(running_app, raise_server_exceptions=False), ORIGIN)


@pytest.fixture
def browser(new_browser: Callable[[], Browser]) -> Browser:
    return new_browser()


@pytest.fixture
def mailbox(factory: sessionmaker[Session], feature_settings: Settings) -> Mailbox:
    return Mailbox(factory, feature_settings)


@pytest.fixture
def scalar(db: Session) -> Callable[..., Any]:
    """Run one SQL query and return its single value."""

    def run(query: str, **values: Any) -> Any:  # noqa: ANN401
        db.rollback()
        return db.scalar(text(query), values)

    return run
