"""Migrations run on an empty database, both ways, and never twice at once."""

import subprocess
from collections.abc import Callable

from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from sqlalchemy import Engine, text

import app.modules.registry  # noqa: F401
from app.infrastructure.orm import Base

StartAlembic = Callable[..., subprocess.Popen[str]]


def finish(process: subprocess.Popen[str]) -> None:
    output, _ = process.communicate(timeout=30)
    assert process.returncode == 0, output


def installed_extensions(engine: Engine) -> set[str]:
    with engine.connect() as connection:
        return set(connection.scalars(text("SELECT extname FROM pg_extension")))


def test_upgrade_prepares_vector_and_fuzzy_text_search(
    empty_database: Engine, start_alembic: StartAlembic
) -> None:
    finish(start_alembic("upgrade", "head"))

    with empty_database.connect() as connection:
        distance = connection.scalar(text("SELECT '[1,0]'::vector <=> '[0,1]'::vector"))
        similarity = connection.scalar(text("SELECT similarity('tomato', 'tomatoes')"))
    assert distance == 1
    assert similarity > 0.5


def test_downgrade_then_upgrade_again(empty_database: Engine, start_alembic: StartAlembic) -> None:
    finish(start_alembic("upgrade", "head"))
    finish(start_alembic("downgrade", "base"))
    assert not {"vector", "pg_trgm"} & installed_extensions(empty_database)

    finish(start_alembic("upgrade", "head"))
    assert {"vector", "pg_trgm"} <= installed_extensions(empty_database)


def test_two_migration_jobs_at_once_both_succeed(
    empty_database: Engine, start_alembic: StartAlembic
) -> None:
    jobs = [start_alembic("upgrade", "head") for _ in range(3)]

    for job in jobs:
        finish(job)
    with empty_database.connect() as connection:
        assert connection.scalar(text("SELECT count(*) FROM alembic_version")) == 1


def test_models_and_migrations_describe_the_same_database(
    empty_database: Engine, start_alembic: StartAlembic
) -> None:
    finish(start_alembic("upgrade", "head"))

    with empty_database.connect() as connection:
        context = MigrationContext.configure(connection, opts={"compare_server_default": True})
        assert compare_metadata(context, Base.metadata) == []
