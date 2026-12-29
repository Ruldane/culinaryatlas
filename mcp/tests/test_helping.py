"""F30 and F31 over MCP: a told recipe, and a dish to rescue."""

import json
from typing import Any

import httpx2 as httpx
import pytest

from tests.conftest import FakeApi
from tests.test_tools import RECIPE, Connect, use

ID = "0198c0de-0000-7000-8000-000000000031"
HELP: dict[str, Any] = {
    "id": ID,
    "kind": "rescue",
    "status": "queued",
    "error": None,
    "kept": None,
    "rescue": None,
    "saved_recipe_id": None,
}


@pytest.mark.anyio
async def test_a_dish_to_throw_away_is_said_with_its_notes(connect: Connect, api: FakeApi) -> None:
    rescue = {
        "throw_away": True,
        "message": "This chicken is not safe.",
        "now": [],
        "next_time": "Keep it cold.",
        "notes": ["poultry"],
    }
    api.answer = httpx.Response(202, json=HELP)
    asked = {"slug": "lentil-soup", "step": 1, "problem": "It smells odd."}
    await use(connect, "rescue_dish", asked)
    api.answer = httpx.Response(200, json=HELP | {"status": "succeeded", "rescue": rescue})
    answer = await use(connect, "get_kitchen_help", {"request_id": ID})

    assert json.loads(api.requests[0].content) == asked
    assert answer["rescue"]["throw_away"] is True
    assert "74 °C" in answer["rescue"]["notes"][0]


@pytest.mark.anyio
async def test_the_doubts_of_a_told_recipe_reach_the_person(connect: Connect, api: FakeApi) -> None:
    line = {"quantity": "", "unit": None, "name": "lentils", "note": "", "section": ""}
    recipe = RECIPE | {"ingredients": [line]}
    kept = {"recipe": recipe, "doubts": ["How many lentils?"], "original": "x", "notes": []}
    done = {"kind": "story", "status": "succeeded", "kept": kept}
    api.answer = httpx.Response(202, json=HELP | done)
    story = "My aunt boiled lentils for an hour."
    told = await use(connect, "tell_family_recipe", {"story": story})
    api.answer = httpx.Response(200, json={"recipe_id": ID})
    saved = await use(connect, "keep_family_recipe", {"request_id": ID})

    assert json.loads(api.requests[0].content) == {"story": story}
    assert told["kept"]["doubts"] == ["How many lentils?"]
    assert told["kept"]["recipe"]["ingredients"][0]["quantity"] == ""
    assert saved == {"recipe_id": ID}
