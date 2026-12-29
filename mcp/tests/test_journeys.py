"""F41 over MCP: around the world in 80 dinners."""

import json
from typing import Any

import httpx2 as httpx
import pytest

from tests.conftest import FakeApi
from tests.test_tools import SUMMARY, Connect, use

STOP = {"code": "TR", "name": "Turkey", "place": 1, "dinner": None}
JOURNEY: dict[str, Any] = {
    "started_on": "2027-01-02",
    "cooked": 0,
    "finished_on": None,
    "stops": [STOP],
    "next": STOP,
    "recipes": [SUMMARY],
}


@pytest.mark.anyio
async def test_the_journey_says_what_to_cook_next(connect: Connect, api: FakeApi) -> None:
    api.answer = httpx.Response(200, json={"journey": JOURNEY, "ready": 80})

    seen = await use(connect, "get_world_journey", {})

    assert seen["journey"]["next"]["name"] == "Turkey"
    assert seen["journey"]["recipes"][0]["slug"] == "lentil-soup"


@pytest.mark.anyio
async def test_a_dinner_moves_the_journey(connect: Connect, api: FakeApi) -> None:
    done = JOURNEY | {"cooked": 1, "next": None, "recipes": [], "finished_on": "2027-01-03"}
    api.answer = httpx.Response(201, json={"journey": done, "ready": 80})
    asked = {"slug": "lentil-soup", "cooked_on": "2027-01-03", "rating": 5}

    made = await use(connect, "cook_journey_stop", asked)

    assert made["journey"]["finished_on"] == "2027-01-03"
    assert json.loads(api.requests[0].content) == asked | {"note": ""}


@pytest.mark.anyio
async def test_a_journey_starts_on_the_day_of_the_person(connect: Connect, api: FakeApi) -> None:
    api.answer = httpx.Response(201, json={"journey": JOURNEY, "ready": 80})

    await use(connect, "start_world_journey", {"today": "2027-01-02"})

    assert json.loads(api.requests[0].content) == {"started_on": "2027-01-02"}
