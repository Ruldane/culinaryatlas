"""Shared base of the database models, and the sessions that use them."""

from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime

from sqlalchemy import DateTime, Engine, MetaData, Text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import Settings
from app.infrastructure.database import create_database_engine

SessionFactory = sessionmaker[Session]


class Base(DeclarativeBase):
    """Constraint names are fixed, so that code and migrations can refer to them."""

    metadata = MetaData(
        naming_convention={
            "ix": "ix_%(column_0_N_label)s",
            "uq": "uq_%(table_name)s_%(column_0_N_name)s",
            "ck": "ck_%(table_name)s_%(constraint_name)s",
            "fk": "fk_%(table_name)s_%(column_0_N_name)s",
            "pk": "pk_%(table_name)s",
        }
    )
    type_annotation_map = {datetime: DateTime(timezone=True), str: Text}  # noqa: RUF012


def create_session_factory(engine: Engine) -> SessionFactory:
    """Objects stay readable after a commit, so services can return them."""
    return sessionmaker(engine, expire_on_commit=False)


@contextmanager
def open_sessions(settings: Settings) -> Iterator[SessionFactory]:
    """Sessions of a job or of a command, with their own short-lived connections."""
    engine = create_database_engine(settings)
    try:
        yield create_session_factory(engine)
    finally:
        engine.dispose()
