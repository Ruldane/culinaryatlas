"""F44 over MCP: a restaurant for one evening."""

import json
from typing import Any

import httpx2 as httpx
import pytest

from tests.conftest import FakeApi
from tests.test_tools import SUMMARY, Connect, use

SUPPER: dict[str, Any] = {
    "id": "0198c0de-0000-7000-8000-000000000009",
    "name": "Chez Ada",
    "host": "Ada",
    "opens_at": "2027-01-09T18:00:00Z",
    "coin": "songs",
    "seats": 6,
    "seats_left": 4,
    "can_book": True,
    "dishes": [{"recipe": SUMMARY, "price": 3}],
    "bookings": [
        {
            "id": "0198c0de-0000-7000-8000-000000000010",
            "name": "Rose",
            "guests": 2,
            "avoids": "Nuts",
        }
    ],
}


@pytest.mark.anyio
async def test_a_restaurant_opens_and_its_link_is_for_the_person(
    connect: Connect, api: FakeApi
) -> None:
    api.answer = httpx.Response(201, json={"supper": SUPPER, "secret": "s3cret"})
    asked = {
        "name": "Chez Ada",
        "opens_at": "2027-01-09T18:00:00+00:00",
        "seats": 6,
        "dishes": [{"slug": "lentil-soup", "price": 3}],
        "coin": "songs",
    }

    made = await use(connect, "open_restaurant", asked)

    assert made["link"] == "http://site.test/table-for-you#token=s3cret"
    assert json.loads(api.requests[0].content) == asked


@pytest.mark.anyio
async def test_what_the_guests_wrote_stays_on_the_site(connect: Connect, api: FakeApi) -> None:
    api.answer = httpx.Response(200, json={"items": [SUPPER]})

    (restaurant,) = (await use(connect, "list_restaurants", {}))["items"]

    assert (restaurant["seats_left"], restaurant["bookings"]) == (4, [{"guests": 2}])
