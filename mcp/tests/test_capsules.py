"""F46 over MCP: words for a later day."""

import json
from typing import Any

import httpx2 as httpx
import pytest

from tests.conftest import FakeApi
from tests.test_tools import Connect, use

CAPSULE: dict[str, Any] = {
    "id": "0198c0de-0000-7000-8000-000000000012",
    "to": "Rose",
    "sender": "Ada",
    "opens_on": "2036-06-01",
    "sealed_at": "2026-12-29T18:00:00Z",
    "open": False,
    "has_voice": False,
    "words": None,
    "recipe": None,
}


@pytest.mark.anyio
async def test_a_capsule_is_closed_and_its_link_is_for_the_person(
    connect: Connect, api: FakeApi
) -> None:
    api.answer = httpx.Response(201, json={"capsule": CAPSULE, "secret": "s3cret"})
    asked = {
        "to": "Rose",
        "words": "Add the lemon at the very end.",
        "opens_on": "2036-06-01",
        "slug": "lentil-soup",
    }

    made = await use(connect, "seal_capsule", asked)

    assert made["link"] == "http://site.test/capsule#token=s3cret"
    assert json.loads(api.requests[0].content) == asked


@pytest.mark.anyio
async def test_what_an_open_capsule_says_stays_on_the_site(connect: Connect, api: FakeApi) -> None:
    api.answer = httpx.Response(
        200, json={"items": [CAPSULE | {"open": True, "words": "My secret"}]}
    )

    (capsule,) = (await use(connect, "list_capsules", {}))["items"]

    assert (capsule["to"], capsule["open"]) == ("Rose", True)
    assert "words" not in capsule
