"""PostgreSQL connection."""

from sqlalchemy import Engine, create_engine, text

from app.core.config import Settings


def create_database_engine(settings: Settings) -> Engine:
    """Create the connection pool. No connection is opened before the first query."""
    return create_engine(
        settings.database_url.get_secret_value(),
        pool_pre_ping=True,
        pool_timeout=settings.dependency_timeout_seconds,
        connect_args={"connect_timeout": settings.dependency_timeout_seconds},
    )


def ping_database(engine: Engine) -> None:
    """Raise when the database does not answer."""
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
