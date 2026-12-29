"""F45 over MCP: a recipe without its name."""

import json
from typing import Any

import httpx2 as httpx
import pytest

from tests.conftest import FakeApi
from tests.test_tools import SUMMARY, Connect, use

GHOST: dict[str, Any] = {
    "id": "0198c0de-0000-7000-8000-000000000011",
    "status": "open",
    "contains": ["milk"],
    "clues": [{"kind": "ingredient", "text": "salt"}],
    "clues_left": 5,
    "guesses": 0,
    "recipe": None,
}


@pytest.mark.anyio
async def test_the_game_starts_with_one_clue(connect: Connect, api: FakeApi) -> None:
    api.answer = httpx.Response(201, json=GHOST)

    met = await use(connect, "meet_ghost_recipe", {})

    assert (met["contains"], met["clues"][0]["text"], met["recipe"]) == (["milk"], "salt", None)


@pytest.mark.anyio
async def test_the_ghost_of_the_person_is_read(connect: Connect, api: FakeApi) -> None:
    api.answer = httpx.Response(200, json={"ghost": GHOST, "found": 2, "escaped": 1})

    page = await use(connect, "get_ghost_recipe", {})

    assert (page["ghost"]["clues_left"], page["found"]) == (5, 2)


@pytest.mark.anyio
async def test_a_guess_is_sent_as_the_person_said_it(connect: Connect, api: FakeApi) -> None:
    named = GHOST | {"status": "found", "recipe": SUMMARY}
    api.answer = httpx.Response(200, json={"answer": "found", "ghost": named})

    told = await use(connect, "guess_ghost_recipe", {"title": "Lentil soup"})

    assert (told["answer"], told["ghost"]["recipe"]["slug"]) == ("found", SUMMARY["slug"])
    assert json.loads(api.requests[0].content) == {"title": "Lentil soup"}


@pytest.mark.anyio
@pytest.mark.parametrize(
    ("tool", "end"), [("ask_ghost_clue", "/clue"), ("release_ghost_recipe", "/give-up")]
)
async def test_the_game_goes_on_or_ends(
    connect: Connect, api: FakeApi, tool: str, end: str
) -> None:
    api.answer = httpx.Response(200, json=GHOST)

    await use(connect, tool, {})

    assert api.requests[0].url.path.endswith(f"/me/ghost{end}")
