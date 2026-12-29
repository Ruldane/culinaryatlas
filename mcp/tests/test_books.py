"""F57: the family book is prepared here, and printed on the site."""

import json

import httpx2 as httpx
import pytest

from tests.conftest import FakeApi
from tests.test_tools import Connect, use

SOUP = {"slug": "soup", "title": "Soup", "mine": True}
BOOK = {
    "title": "Ours",
    "dedication": "",
    "with_notes": True,
    "recipes": [SOUP],
    "gone": 0,
    "ideas": {"mine": [SOUP], "cooked": [], "favorites": []},
}


@pytest.mark.anyio
async def test_the_book_is_read_and_filled(connect: Connect, api: FakeApi) -> None:
    api.answer = httpx.Response(200, json=BOOK)

    assert await use(connect, "get_family_book", {}) == BOOK
    await use(connect, "add_to_family_book", {"slugs": ["soup"], "title": "Ours"})

    read, added = api.requests
    assert (read.method, read.url.path) == ("GET", "/api/v1/me/book")
    assert (added.method, added.url.path) == ("POST", "/api/v1/me/book/recipes")
    assert json.loads(added.content) == {"slugs": ["soup"], "title": "Ours", "dedication": ""}
