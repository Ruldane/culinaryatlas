"""F37 over MCP: the same dish in two distant kitchens."""

import json
from typing import Any

import httpx2 as httpx
import pytest

from tests.conftest import FakeApi
from tests.test_tools import SUMMARY, Connect, use

NUMBER = "0198c0de-0000-7000-8000-000000000009"
SEAT = {"name": "Ada", "joined": True, "steps_done": 0, "seated": False}
ROOM: dict[str, Any] = {
    "id": NUMBER,
    "recipe": SUMMARY,
    "serve_at": "2027-01-01T19:30:00Z",
    "now": "2027-01-01T18:00:00Z",
    "seconds": 1800,
    "steps": [
        {
            "dish": 0,
            "step": 1,
            "instruction": "Simmer.",
            "starts_before": 1800,
            "seconds": 1800,
            "hands": False,
            "estimated": False,
        }
    ],
    "host": SEAT,
    "guest": SEAT | {"name": None, "joined": False},
    "mine": "host",
}


@pytest.mark.anyio
async def test_a_dinner_is_planned_and_its_link_is_for_the_person(
    connect: Connect, api: FakeApi
) -> None:
    api.answer = httpx.Response(201, json={"dinner": ROOM, "secret": "s3cret"})

    made = await use(
        connect,
        "plan_shared_dinner",
        {"slug": "lentil-soup", "serve_at": "2027-01-01T20:30:00+01:00"},
    )

    assert made["link"] == "http://site.test/together#token=s3cret"
    assert made["dinner"]["recipe"]["link"] == "http://site.test/recipes/lentil-soup"
    assert json.loads(api.requests[0].content) == {
        "slug": "lentil-soup",
        "serve_at": "2027-01-01T20:30:00+01:00",
    }


@pytest.mark.anyio
async def test_the_other_kitchen_can_be_followed_and_the_meal_moved(
    connect: Connect, api: FakeApi
) -> None:
    api.answer = httpx.Response(200, json=ROOM)
    room = await use(connect, "get_shared_dinner", {"dinner_id": NUMBER})
    await use(connect, "move_shared_dinner", {"dinner_id": NUMBER, "minutes": 10})

    assert room["guest"]["joined"] is False
    assert [request.url.path for request in api.requests] == [
        f"/api/v1/me/dinners/{NUMBER}",
        f"/api/v1/me/dinners/{NUMBER}/move",
    ]
