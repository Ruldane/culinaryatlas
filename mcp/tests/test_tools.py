"""The tools and the resources, with the answers that the API gives."""

import json
from collections.abc import Callable
from typing import Any

import httpx2 as httpx
import pytest
from mcp import Client, MCPError

from tests.conftest import TOKEN, FakeApi

Connect = Callable[..., Client]

SUMMARY: dict[str, Any] = {
    "slug": "lentil-soup",
    "title": "Lentil soup",
    "description": "Warm.",
    "total_minutes": 40,
    "difficulty": "easy",
    "course": "main",
    "origin": "ai",
    "countries": [{"code": "TR", "name": "Turkey"}],
    "photo": None,
}
RECIPE: dict[str, Any] = SUMMARY | {
    "servings": 4,
    "prep_minutes": 10,
    "cook_minutes": 30,
    "terms": [],
    "ingredients": [{"section": None, "text": "200 g lentils", "name": "lentils"}],
    "steps": [{"instruction": "Simmer.", "duration_seconds": 1800}],
    "contains": [],
    "unchecked": [],
    "source": None,
    "author": None,
    "adapted_from": None,
}
RUN: dict[str, Any] = {
    "id": "0198c0de-0000-7000-8000-000000000001",
    "thread_id": "0198c0de-0000-7000-8000-000000000002",
    "kind": "adapt",
    "question": "milder",
    "status": "succeeded",
    "stage": None,
    "error": None,
    "created_at": "2026-12-28T10:00:00Z",
    "saved_recipe_id": None,
    "answer": {
        "kind": "recipe",
        "written_by": "ai",
        "fallback": None,
        "message": "",
        "enough": True,
        "recipes": [],
        "recipe": RECIPE | {"slug": "", "adapted_from": {"slug": "lentil-soup", "title": "Soup"}},
        "changes": ["Less pepper."],
        "notes": ["poultry", "new_code"],
    },
}


async def use(connect: Connect, tool: str, arguments: dict[str, Any]) -> Any:  # noqa: ANN401
    async with connect() as client:
        result = await client.call_tool(tool, arguments)
    assert not result.is_error, result.content
    return result.structured_content


@pytest.mark.anyio
async def test_a_search_returns_recipes_that_can_be_cited(connect: Connect, api: FakeApi) -> None:
    api.answer = httpx.Response(
        200, json={"items": [SUMMARY], "total": 1, "approximate": False, "next_cursor": None}
    )

    found = await use(
        connect, "search_recipes", {"query": "soup", "ingredients": ["lentil"], "country": "TR"}
    )

    (item,) = found["items"]
    assert (item["slug"], item["origin"]) == ("lentil-soup", "ai")
    assert item["link"] == "http://site.test/recipes/lentil-soup"
    (request,) = api.requests
    assert request.headers["Authorization"] == f"Bearer {TOKEN}"
    assert request.headers["X-Request-ID"]
    assert dict(request.url.params) == {
        "query": "soup",
        "ingredient": "lentil",
        "country": "TR",
        "limit": "10",
    }


@pytest.mark.anyio
async def test_a_recipe_keeps_its_origin_and_credits(connect: Connect, api: FakeApi) -> None:
    source = {
        "title": "Lentil Soup",
        "url": "https://example.org/soup",
        "attribution": "Example authors",
        "license": "CC BY-SA 4.0",
        "license_url": "https://creativecommons.org/licenses/by-sa/4.0/",
        "revision": "1",
    }
    api.answer = httpx.Response(200, json=RECIPE | {"origin": "imported", "source": source})

    recipe = await use(connect, "get_recipe", {"slug": "lentil-soup"})

    assert recipe["source"]["attribution"] == "Example authors"
    assert recipe["ingredients"] == [{"section": None, "text": "200 g lentils"}]
    assert api.requests[0].url.path == "/api/v1/recipes/lentil-soup"


@pytest.mark.anyio
async def test_matches_say_what_is_missing(connect: Connect, api: FakeApi) -> None:
    match = {"recipe": SUMMARY, "have": ["lentils"], "missing": ["onion"], "unchecked": []}
    api.answer = httpx.Response(
        200,
        json={
            "items": [match | {"staples": []}],
            "unknown": [],
            "left_out_groups": ["milk"],
            "left_out_foods": [],
        },
    )

    found = await use(
        connect, "match_ingredients", {"have": ["lentils", "salt"], "without_groups": ["milk"]}
    )

    assert found["items"][0]["missing"] == ["onion"]
    assert found["left_out_groups"] == ["milk"]
    assert api.requests[0].url.params.get_list("have") == ["lentils", "salt"]


@pytest.mark.anyio
async def test_an_adaptation_is_asked_once_then_read(connect: Connect, api: FakeApi) -> None:
    api.answer = httpx.Response(202, json=RUN | {"status": "queued", "answer": None})
    started = await use(
        connect, "request_adaptation", {"slug": "lentil-soup", "change": "milder", "servings": 2}
    )
    api.answer = httpx.Response(200, json=RUN)
    run = await use(connect, "get_assistant_run", {"run_id": started["id"]})

    asked, _ = api.requests
    assert json.loads(asked.content) == {
        "question": "milder",
        "recipe": "lentil-soup",
        "servings": 2,
    }
    assert asked.headers["Idempotency-Key"]
    answer = run["answer"]
    # No slug and no link: the written recipe is not public.
    assert "link" not in answer["recipe"]
    assert answer["recipe"]["adapted_from"]["link"] == "http://site.test/recipes/lentil-soup"
    assert "74 °C" in answer["notes"][0]
    assert answer["notes"][1] == "new_code"


@pytest.mark.anyio
async def test_the_catalog_is_also_made_of_resources(connect: Connect, api: FakeApi) -> None:
    async with connect() as client:
        api.answer = httpx.Response(200, json=RECIPE)
        recipe = await client.read_resource("culinary://recipes/lentil-soup")
        api.answer = httpx.Response(200, json={"items": []})
        cuisines = await client.read_resource("culinary://cuisines")
        sent = len(api.requests)
        with pytest.raises(MCPError):
            await client.read_resource("culinary://recipes/..%2Fadmin")

    assert json.loads(recipe.contents[0].text)["title"] == "Lentil soup"
    assert json.loads(cuisines.contents[0].text) == {"items": []}
    assert len(api.requests) == sent
