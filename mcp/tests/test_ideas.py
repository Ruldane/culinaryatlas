"""F34 to F36 and the basket over MCP."""

import json

import httpx2 as httpx
import pytest

from tests.conftest import FakeApi
from tests.test_tools import SUMMARY, Connect, use


@pytest.mark.anyio
async def test_a_table_sends_what_guests_avoid_and_no_name(connect: Connect, api: FakeApi) -> None:
    dish = {
        "recipe": SUMMARY,
        "unchecked": ["stock"],
        "conflicts": [{"guest": 1, "lines": ["200 g lentils"]}],
    }
    answer = {"suits": [], "almost": [dish], "left_out_groups": ["milk"], "left_out_foods": []}
    api.answer = httpx.Response(200, json=answer)

    guests = [{"groups": ["milk"]}, {"foods": ["lentils"]}]
    table = await use(connect, "set_table", {"guests": guests, "max_minutes": 60})

    assert json.loads(api.requests[0].content) == {
        "guests": [{"groups": ["milk"], "foods": []}, {"groups": [], "foods": ["lentils"]}],
        "max_time": 60,
    }
    assert table["almost"][0]["unchecked"] == ["stock"]
    assert table["almost"][0]["conflicts"][0]["guest"] == 1


@pytest.mark.anyio
async def test_a_timeline_says_which_times_are_guesses(connect: Connect, api: FakeApi) -> None:
    step = {
        "dish": 0,
        "step": 1,
        "instruction": "Simmer.",
        "starts_before": 1800,
        "seconds": 1800,
        "hands": False,
        "estimated": True,
    }
    answer = {"recipes": [SUMMARY], "seconds": 1800, "steps": [step]}
    api.answer = httpx.Response(200, json=answer)

    timeline = await use(connect, "plan_timeline", {"slugs": ["lentil-soup", "bread"]})

    assert api.requests[0].url.params.get_list("slug") == ["lentil-soup", "bread"]
    assert timeline["steps"][0]["estimated"] is True


@pytest.mark.anyio
async def test_cousins_say_what_they_share(connect: Connect, api: FakeApi) -> None:
    items = [{"recipe": SUMMARY, "shared": ["lentils"]}]
    api.answer = httpx.Response(200, json={"items": items})

    found = await use(connect, "find_cousins", {"slug": "dal"})

    assert api.requests[0].url.path == "/api/v1/recipes/dal/cousins"
    assert found["items"][0]["shared"] == ["lentils"]


@pytest.mark.anyio
async def test_a_basket_never_asks_for_the_pantry(connect: Connect, api: FakeApi) -> None:
    line = {
        "name": "lentils",
        "quantity": "0.4",
        "unit": "kg",
        "sources": ["Lentil soup"],
        "at_home": None,
        "aisle": "pantry",
    }
    dish = {"slug": "lentil-soup", "title": "Lentil soup", "servings": 8}
    api.answer = httpx.Response(200, json={"dishes": [dish], "lines": [line], "gone": []})

    basket = await use(
        connect, "fill_basket", {"recipes": [{"slug": "lentil-soup", "servings": 8}]}
    )

    assert json.loads(api.requests[0].content)["use_pantry"] is False
    assert basket["lines"][0]["quantity"] == 0.4
