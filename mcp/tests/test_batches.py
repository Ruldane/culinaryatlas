"""F54: one cooking for several meals."""

import json

import httpx2 as httpx
import pytest

from tests.conftest import FakeApi
from tests.test_tools import SUMMARY, Connect, use

WANTED = {"slugs": ["tagine"], "cooked_on": "2027-01-03", "people": 2, "meals": 2}


@pytest.mark.anyio
async def test_the_days_are_shown_before_planning(connect: Connect, api: FakeApi) -> None:
    dish = {"recipe": SUMMARY, "servings": 4, "fridge_days": 2, "notes": ["freezer"]}
    meal = {"slug": "tagine", "title": "Tagine", "day": "2027-01-03", "kept": None}
    later = meal | {"day": "2027-01-05", "kept": "fridge"}
    api.answer = httpx.Response(200, json={"dishes": [dish], "meals": [meal, later]})

    plan = await use(connect, "plan_batch", WANTED)

    assert [one["kept"] for one in plan["meals"]] == [None, "fridge"]
    (request,) = api.requests
    assert request.url.path == "/api/v1/me/meal-plan/batches/preview"
    assert json.loads(request.content) == WANTED | {"slot": "dinner", "days": None}


@pytest.mark.anyio
async def test_the_chosen_days_are_kept(connect: Connect, api: FakeApi) -> None:
    batch = {"id": "0198c0de-0000-7000-8000-000000000054", "cooked_on": "2027-01-03", "cooks": 4}
    meal = {"day": "2027-01-06", "slot": "lunch", "servings": 2, "recipe": SUMMARY}
    api.answer = httpx.Response(
        201, json={"items": [meal | {"id": batch["id"], "batch": batch | {"kept": "freezer"}}]}
    )
    days = ["2027-01-03", "2027-01-06"]

    kept = await use(connect, "keep_batch", WANTED | {"slot": "lunch", "days": days})

    assert kept["items"][0]["batch"]["kept"] == "freezer"
    (request,) = api.requests
    assert (request.method, request.url.path) == ("POST", "/api/v1/me/meal-plan/batches")
    assert json.loads(request.content)["days"] == days
