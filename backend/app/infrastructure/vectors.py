"""The vector type of pgvector, for SQLAlchemy."""

from collections.abc import Callable
from typing import Any

from sqlalchemy import Dialect
from sqlalchemy.dialects.postgresql.base import ischema_names
from sqlalchemy.types import UserDefinedType

DIMENSION = 384


class Vector(UserDefinedType[list[float]]):
    """A list of numbers that PostgreSQL can compare."""

    cache_ok = True

    def __init__(self, dimension: int = DIMENSION) -> None:
        self.dimension = dimension

    def get_col_spec(self, **_: Any) -> str:  # noqa: ANN401
        """Return the name of the type in SQL."""
        return f"vector({self.dimension})"

    def bind_processor(self, dialect: Dialect) -> Callable[[list[float] | None], str | None]:
        """Write the numbers as pgvector reads them."""

        def write(numbers: list[float] | None) -> str | None:
            return None if numbers is None else "[" + ",".join(map(str, numbers)) + "]"

        return write

    def result_processor(self, dialect: Dialect, coltype: object) -> Callable[[str], list[float]]:
        """Read the numbers back."""
        return lambda value: [float(number) for number in value.strip("[]").split(",")]


# Without this line, SQLAlchemy warns when it reads the tables.
ischema_names["vector"] = Vector
