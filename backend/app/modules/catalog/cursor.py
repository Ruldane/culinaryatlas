"""Mark a place in a sorted list, so that new recipes never shift the next page."""

import json
from base64 import urlsafe_b64decode, urlsafe_b64encode
from datetime import datetime
from decimal import Decimal
from uuid import UUID

from app.core.errors import ApiError


def encode_cursor(value: datetime | Decimal, recipe_id: UUID) -> str:
    """Remember the sort value and the identifier of the last recipe of a page."""
    text = value.isoformat() if isinstance(value, datetime) else str(value)
    return urlsafe_b64encode(json.dumps([text, str(recipe_id)]).encode()).decode().rstrip("=")


def decode_cursor(
    cursor: str, kind: type[datetime] | type[Decimal]
) -> tuple[datetime | Decimal, UUID]:
    """Read a cursor. It comes from the address bar, so anything can be in it."""
    try:
        text, recipe_id = json.loads(urlsafe_b64decode(cursor + "=" * (-len(cursor) % 4)))
        value = datetime.fromisoformat(text) if kind is datetime else Decimal(text)
        if isinstance(value, Decimal) and not value.is_finite():
            raise ValueError
        if isinstance(value, datetime) and value.tzinfo is None:
            raise ValueError
        return value, UUID(recipe_id)
    except (ValueError, TypeError, ArithmeticError, AttributeError):
        raise ApiError(400, "cursor_invalid", "This page of results does not exist.") from None
