"""What the server offers, and what it says when something is refused or broken."""

import json
import logging
from collections.abc import Callable
from pathlib import Path
from typing import Any, get_args

import httpx2 as httpx
import pytest
from mcp import Client

from culinary_mcp.answers import household
from culinary_mcp.tools import assistant, discovery, housekeeping
from tests.conftest import TOKEN, FakeApi

CONTRACT = Path(__file__).parents[2] / "contracts" / "openapi.json"
READY = {"ready": True, "checks": {"database": "ok", "queue": "ok"}}
TOOLS = {
    "get_service_status",
    "search_recipes",
    "list_cuisines",
    "match_ingredients",
    "get_recipe",
    "request_adaptation",
    "get_assistant_run",
    "plan_shared_dinner",
    "list_shared_dinners",
    "get_shared_dinner",
    "move_shared_dinner",
    "list_postcards",
    "write_postcard",
    "travel_in_time",
    "get_recipe_history",
    "get_lost_dish",
    "find_lost_dish",
    "answer_lost_dish",
    "get_world_journey",
    "start_world_journey",
    "cook_journey_stop",
    "list_duels",
    "start_duel",
    "vote_in_duel",
    "cook_for_weather",
    "list_restaurants",
    "open_restaurant",
    "get_ghost_recipe",
    "meet_ghost_recipe",
    "ask_ghost_clue",
    "guess_ghost_recipe",
    "release_ghost_recipe",
    "list_capsules",
    "seal_capsule",
    "get_kitchen_help",
    "set_table",
    "plan_timeline",
    "find_cousins",
    "fill_basket",
    "get_pantry",
    "plan_against_waste",
    "find_next_buys",
    "read_cooking_journal",
    "get_passport",
    "get_meal_plan",
    "list_shopping_lists",
    "get_shopping_list",
    "list_favorites",
    "get_suggestions",
    "add_to_pantry",
    "plan_meal",
    "keep_shopping_list",
    "write_in_journal",
    "keep_recipe",
    "rescue_dish",
    "tell_family_recipe",
    "keep_family_recipe",
}
# None of them can publish, send, or delete.
CHANGING = {
    "add_to_pantry",
    "plan_meal",
    "keep_shopping_list",
    "write_in_journal",
    "keep_recipe",
    "rescue_dish",
    "tell_family_recipe",
    "keep_family_recipe",
    "seal_capsule",
    "release_ghost_recipe",
    "guess_ghost_recipe",
    "ask_ghost_clue",
    "meet_ghost_recipe",
    "open_restaurant",
    "vote_in_duel",
    "start_duel",
    "cook_journey_stop",
    "start_world_journey",
    "answer_lost_dish",
    "find_lost_dish",
    "write_postcard",
    "request_adaptation",
    "plan_shared_dinner",
    "move_shared_dinner",
}
# The routes behind the tools, as the contract writes them.
ROUTES = {
    "get": [
        "recipes/{slug}/cousins",
        "ideas/timeline",
        "me/pantry/items",
        "me/ideas/waste",
        "me/ideas/next-buys",
        "me/journal",
        "me/passport",
        "me/meal-plan",
        "me/shopping-lists",
        "me/shopping-lists/{list_id}",
        "me/favorites",
        "me/suggestions",
        "assistant/kitchen-help/{request_id}",
        "me/capsules",
        "me/ghost",
        "me/restaurants",
        "weather",
        "duels",
        "me/journey",
        "assistant/memories/{round_id}",
        "countries/{code}/time",
        "recipes/{slug}/time",
        "me/postcards",
        "recipes",
        "recipes/{slug}",
        "cuisines",
        "matches",
        "assistant/runs/{run_id}",
        "me/dinners",
        "me/dinners/{dinner_id}",
    ],
    "put": ["me/favorites/{slug}"],
    "post": [
        "ideas/table",
        "basket",
        "me/pantry/items",
        "me/meal-plan/entries",
        "me/shopping-lists/from-basket",
        "me/journal",
        "assistant/rescues",
        "assistant/told-recipes",
        "assistant/kitchen-help/{request_id}/save",
        "me/capsules",
        "me/ghost",
        "me/ghost/clue",
        "me/ghost/guess",
        "me/ghost/give-up",
        "me/restaurants",
        "duels",
        "duels/{duel_id}/vote",
        "me/journey",
        "me/journey/dinners",
        "assistant/memories",
        "assistant/memories/{round_id}/answers",
        "me/postcards",
        "assistant/runs",
        "me/dinners",
        "me/dinners/{dinner_id}/move",
    ],
}

Connect = Callable[..., Client]


def refusal(status: int, code: str) -> httpx.Response:
    error = {"code": code, "message": "words of the API, hunter2", "request_id": "r-1"}
    return httpx.Response(status, json={"error": error})


@pytest.mark.anyio
async def test_exposes_only_the_agreed_tools(connect: Connect) -> None:
    async with connect() as client:
        tools = {tool.name: tool for tool in (await client.list_tools()).tools}

    # Nothing publishes, administers, reads private messages, or runs a command or a query.
    assert set(tools) == TOOLS
    changing = {name for name, tool in tools.items() if not (tool.annotations or 1).read_only_hint}
    assert changing == CHANGING
    assert all(tool.description and tool.output_schema for tool in tools.values())
    for tool in tools.values():
        properties = tool.input_schema.get("properties", {})
        assert not {"user_id", "token", "url", "sql"} & set(properties)


def test_the_choices_are_those_of_the_api() -> None:
    contract = json.loads(CONTRACT.read_text(encoding="utf-8"))
    schemas = contract["components"]["schemas"]

    assert list(get_args(discovery.Group)) == schemas["FoodGroup"]["enum"]
    assert list(get_args(household.Slot)) == schemas["Slot"]["enum"]
    units = schemas["NewPantryItem"]["properties"]["unit"]["anyOf"][0]["enum"]
    assert list(get_args(housekeeping.Unit)) == units
    assert set(get_args(assistant.Appliance)) < set(schemas["Appliance"]["enum"])
    for method, paths in ROUTES.items():
        for path in paths:
            assert method in contract["paths"][f"/api/v1/{path}"]


@pytest.mark.anyio
@pytest.mark.parametrize("status", [200, 503])
async def test_reports_the_state_given_by_the_api(
    status: int, connect: Connect, api: FakeApi
) -> None:
    report = READY | {"ready": status == 200}
    api.answer = httpx.Response(status, json=report)
    async with connect(token="") as client:
        result = await client.call_tool("get_service_status", {})

    assert not result.is_error
    assert result.structured_content == report
    assert "Authorization" not in api.requests[0].headers


@pytest.mark.anyio
@pytest.mark.parametrize("tool", ["get_service_status", "list_cuisines"])
@pytest.mark.parametrize(
    "answer",
    [
        httpx.ConnectError("refused by http://api.test with password hunter2"),
        httpx.ReadTimeout("too slow, hunter2"),
        httpx.Response(500, text="Traceback: hunter2"),
        httpx.Response(200, text="not json, hunter2"),
        httpx.Response(200, json={"unexpected": "hunter2"}),
    ],
)
async def test_a_failure_is_a_clear_error_without_its_cause(
    tool: str,
    answer: httpx.Response | Exception,
    connect: Connect,
    api: FakeApi,
    caplog: pytest.LogCaptureFixture,
) -> None:
    api.answer = answer
    with caplog.at_level(logging.DEBUG, logger="culinary_mcp"):
        async with connect() as client:
            result = await client.call_tool(tool, {})

    assert result.is_error
    text = str(result.content)
    assert "did not give a usable answer" in text
    assert "hunter2" not in text + caplog.text
    assert TOKEN not in text + caplog.text


@pytest.mark.anyio
@pytest.mark.parametrize(
    ("answer", "words"),
    [
        (refusal(401, "token_invalid"), "wrong, expired or revoked"),
        (refusal(403, "scope_missing"), "does not allow this"),
        (refusal(404, "not_found"), "Nothing public has this name"),
        (refusal(409, "assistant_busy"), "already being written"),
        (refusal(422, "invalid_request"), "refused these values"),
        (refusal(429, "rate_limited"), "Wait a minute"),
        (refusal(500, "internal_error"), "Request r-1"),
    ],
)
async def test_a_refusal_is_explained_in_our_own_words(
    answer: httpx.Response, words: str, connect: Connect, api: FakeApi
) -> None:
    api.answer = answer
    async with connect() as client:
        result = await client.call_tool("get_recipe", {"slug": "lentil-soup"})

    assert result.is_error
    assert words in str(result.content)
    assert "hunter2" not in str(result.content)


@pytest.mark.anyio
async def test_without_a_token_nothing_is_sent(connect: Connect, api: FakeApi) -> None:
    async with connect(token="") as client:
        result = await client.call_tool("search_recipes", {"query": "soup"})

    assert result.is_error
    assert "CULINARY_API_TOKEN" in str(result.content)
    assert api.requests == []


@pytest.mark.anyio
@pytest.mark.parametrize(
    ("tool", "arguments"),
    [
        ("get_recipe", {"slug": "../admin/invitations"}),
        ("get_recipe", {"slug": "soup?x=1"}),
        ("search_recipes", {"limit": 5000}),
        ("search_recipes", {"country": "Morocco"}),
        ("match_ingredients", {"have": []}),
        ("match_ingredients", {"have": ["egg"], "without_groups": ["cats"]}),
        ("request_adaptation", {"slug": "soup", "change": ""}),
        ("get_assistant_run", {"run_id": "../threads"}),
    ],
)
async def test_invalid_arguments_never_reach_the_api(
    tool: str, arguments: dict[str, Any], connect: Connect, api: FakeApi
) -> None:
    async with connect() as client:
        result = await client.call_tool(tool, arguments)

    assert result.is_error
    assert api.requests == []


@pytest.mark.anyio
async def test_an_answer_without_end_is_cut(connect: Connect, api: FakeApi) -> None:
    api.answer = httpx.Response(200, content=b"[" * 5000)
    async with connect(max_answer_bytes=1000) as client:
        result = await client.call_tool("list_cuisines", {})

    assert result.is_error
    assert "too long" in str(result.content)
