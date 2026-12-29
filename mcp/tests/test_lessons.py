"""F55 and F56: children in the kitchen, and the gestures."""

import httpx2 as httpx
import pytest

from tests.conftest import FakeApi
from tests.test_tools import Connect, use

POACH = {
    "id": "poach",
    "name": "Poach",
    "words": ["poach", "poached"],
    "what": "Cook in hot liquid.",
    "how": ["Heat.", "Slide.", "Lift."],
    "watch": "No bubble.",
}


@pytest.mark.anyio
async def test_a_gesture_is_found_by_the_word_of_a_recipe(connect: Connect, api: FakeApi) -> None:
    api.answer = httpx.Response(200, json={"items": [POACH]})

    names = await use(connect, "list_gestures", {})
    gesture = await use(connect, "explain_gesture", {"gesture": "Poached", "language": "en"})

    assert names == {"items": [{key: POACH[key] for key in ("id", "name", "what")}]}
    assert gesture["how"] == ["Heat.", "Slide.", "Lift."]
    assert api.requests[-1].url.path == "/api/v1/gestures"


@pytest.mark.anyio
async def test_an_unknown_gesture_is_not_invented(connect: Connect, api: FakeApi) -> None:
    api.answer = httpx.Response(200, json={"items": [POACH]})

    async with connect() as client:
        result = await client.call_tool("explain_gesture", {"gesture": "sous vide"})

    assert result.is_error


@pytest.mark.anyio
async def test_a_recipe_is_shared_with_a_child(connect: Connect, api: FakeApi) -> None:
    who = {"3-5": "adult", "6-8": "adult", "9-12": "together"}
    step = {
        "position": 1,
        "instruction": "Simmer.",
        "who": who,
        "dangers": ["heat"],
        "jobs": [],
    }
    api.answer = httpx.Response(200, json={"slug": "stew", "title": "Stew", "steps": [step]})

    shared = await use(connect, "share_with_child", {"slug": "stew"})

    assert shared["steps"][0]["who"] == who
    assert api.requests[0].url.path == "/api/v1/recipes/stew/little-chefs"
