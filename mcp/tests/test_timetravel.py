"""F39 over MCP: the kitchens of the past, with sources."""

from typing import Any

import httpx2 as httpx
import pytest

from tests.conftest import FakeApi
from tests.test_tools import SUMMARY, Connect, use

ARRIVAL: dict[str, Any] = {
    "food": "tomato",
    "name": "Tomato",
    "year": 1548,
    "precision": "year",
    "note": "First written mention.",
    "source_title": "A history",
    "source_publisher": "A university",
    "source_url": "https://example.org/tomato",
}
ITALY = {"code": "IT", "name": "Italy"}


@pytest.mark.anyio
async def test_a_country_in_a_year_keeps_the_sources(connect: Connect, api: FakeApi) -> None:
    api.answer = httpx.Response(
        200,
        json={
            "country": ITALY,
            "region": "Southern Europe",
            "year": 1400,
            "recipe_count": 2,
            "possible_count": 1,
            "missing": [ARRIVAL | {"recipe_count": 1}],
            "possible": [SUMMARY],
            "impossible": [],
        },
    )

    then = await use(connect, "travel_in_time", {"country": "IT", "year": 1400})

    assert api.requests[0].url.path.endswith("/countries/IT/time")
    assert api.requests[0].url.params["year"] == "1400"
    assert then["missing"][0]["source_url"] == ARRIVAL["source_url"]


@pytest.mark.anyio
async def test_a_dish_says_what_no_source_knows(connect: Connect, api: FakeApi) -> None:
    past = {
        "country": ITALY,
        "region": "Southern Europe",
        "possible_since": 1548,
        "arrivals": [ARRIVAL],
    }
    api.answer = httpx.Response(200, json={"countries": [past], "not_known": ["basil"]})

    history = await use(connect, "get_recipe_history", {"slug": "lentil-soup"})

    assert history["countries"][0]["possible_since"] == 1548
    assert history["not_known"] == ["basil"]
