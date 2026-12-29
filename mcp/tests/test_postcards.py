"""F38 over MCP: a dish sent as a postcard."""

import json
from typing import Any

import httpx2 as httpx
import pytest

from tests.conftest import FakeApi
from tests.test_tools import SUMMARY, Connect, use

CARD: dict[str, Any] = {
    "id": "0198c0de-0000-7000-8000-000000000007",
    "to": "Rose",
    "words": "It smells of cumin.",
    "signature": "Ada",
    "country": {"code": "TR", "name": "Turkey"},
    "recipe": SUMMARY,
    "written_at": "2027-01-01T18:00:00Z",
    "opened_at": None,
}


@pytest.mark.anyio
async def test_a_card_is_written_and_its_link_is_for_the_person(
    connect: Connect, api: FakeApi
) -> None:
    api.answer = httpx.Response(201, json={"postcard": CARD, "secret": "s3cret"})
    asked = {"slug": "lentil-soup", "to": "Rose", "words": "It smells of cumin."}

    made = await use(connect, "write_postcard", asked)

    assert made["link"] == "http://site.test/card#token=s3cret"
    assert json.loads(api.requests[0].content) == asked


@pytest.mark.anyio
async def test_a_card_stays_readable_without_its_recipe(connect: Connect, api: FakeApi) -> None:
    api.answer = httpx.Response(200, json={"items": [CARD | {"recipe": None}]})

    (card,) = (await use(connect, "list_postcards", {}))["items"]

    assert (card["recipe"], card["opened_at"]) == (None, None)
