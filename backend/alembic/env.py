"""Alembic environment. The database URL comes from the application settings."""

from sqlalchemy import text

from alembic import context
from app.core.config import Settings
from app.infrastructure.database import create_database_engine

# Any constant works, as long as every migration job of this project uses the same one.
MIGRATION_LOCK = 7_204_118


def run_migrations() -> None:
    """Apply the migrations in one transaction, one job at a time."""
    engine = create_database_engine(Settings())
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=None)
        with context.begin_transaction():
            # Two replicas may start together: the second waits here, then finds nothing to do.
            connection.execute(text("SELECT pg_advisory_xact_lock(:key)"), {"key": MIGRATION_LOCK})
            context.run_migrations()
    engine.dispose()


if context.is_offline_mode():
    raise SystemExit("Offline migrations are not supported: they would skip the lock.")

run_migrations()
