"""What a person keeps at home, over MCP: pantry, meals, lists, journal and kept recipes."""

import json
from typing import Any

import httpx2 as httpx
import pytest

from tests.conftest import FakeApi
from tests.test_tools import SUMMARY, Connect, use

ID = "0198c0de-0000-7000-8000-000000000021"
FOOD = {
    "name": "leeks",
    "quantity": "2",
    "unit": None,
    "expires_on": "2026-12-30",
    "frozen": False,
}
EXPIRING = {"name": "leeks", "expires_on": "2026-12-30"}
MATCH = {"recipe": SUMMARY, "have": ["leeks"], "missing": [], "staples": [], "unchecked": []}
ENTRY: dict[str, Any] = {
    "id": ID,
    "title": "Lentil soup",
    "cooked_on": "2026-12-28",
    "rating": 4,
    "note": "Good.",
    "next_time": "More lemon.",
    "recipe": SUMMARY,
}
MEAL = {"id": ID, "day": "2026-12-30", "slot": "dinner", "servings": 2, "recipe": SUMMARY}
LINE = {
    "id": ID,
    "name": "lentils",
    "quantity": "200",
    "unit": "g",
    "sources": ["Lentil soup"],
    "at_home": "staple",
    "bought": False,
}
SHOPPING = {"id": ID, "name": "Friday", "created_at": "2026-12-29T10:00:00Z", "items": [LINE]}
LISTED = {
    "id": ID,
    "name": "Friday",
    "created_at": "2026-12-29T10:00:00Z",
    "left": 1,
    "bought": 0,
}
STAMP = {
    "code": "TR",
    "name": "Turkey",
    "continent": "Asia",
    "times": 1,
    "first_on": "2026-12-28",
    "dishes": ["Lentil soup"],
}
REMINDER = {
    "due": "2026-12-29",
    "kind": "soak",
    "must": True,
    "late": False,
    "text": "Soak the lentils overnight.",
    "step": 1,
    "meal": MEAL,
}
REASON = {"kind": "food", "name": "lentils", "because": "Dal"}


@pytest.mark.anyio
@pytest.mark.parametrize(
    ("tool", "arguments", "path", "answer"),
    [
        ("get_pantry", {}, "/me/pantry/items", {"items": [FOOD], "reads_photos": True}),
        (
            "get_reminders",
            {"today": "2026-12-29"},
            "/me/reminders?today=2026-12-29",
            {"items": [REMINDER]},
        ),
        (
            "plan_against_waste",
            {"start": "2026-12-29", "days": 3},
            "/me/ideas/waste?start=2026-12-29&days=3",
            {
                "ideas": [{"day": "2026-12-29", "match": MATCH, "saves": [EXPIRING]}],
                "left": [EXPIRING],
            },
        ),
        (
            "find_next_buys",
            {},
            "/me/ideas/next-buys",
            {"ready": 3, "items": [{"name": "lemon", "count": 2, "recipes": [SUMMARY]}]},
        ),
        (
            "read_cooking_journal",
            {"slug": "lentil-soup", "before": ID},
            f"/me/journal?slug=lentil-soup&before={ID}",
            {"items": [ENTRY], "next_before": None},
        ),
        (
            "get_passport",
            {},
            "/me/passport",
            {
                "stamps": [STAMP],
                "continents": [{"name": "Asia", "cooked": 1, "total": 40}],
                "next": [SUMMARY],
            },
        ),
        (
            "get_meal_plan",
            {"start": "2026-12-29", "end": "2027-01-04"},
            "/me/meal-plan?start=2026-12-29&end=2027-01-04",
            {"items": [MEAL]},
        ),
        ("list_shopping_lists", {}, "/me/shopping-lists", {"items": [LISTED]}),
        ("get_shopping_list", {"list_id": ID}, f"/me/shopping-lists/{ID}", SHOPPING),
        ("list_favorites", {}, "/me/favorites", {"items": [SUMMARY], "next_cursor": None}),
        (
            "get_suggestions",
            {},
            "/me/suggestions",
            {"personal": True, "items": [{"recipe": SUMMARY, "reason": REASON}]},
        ),
    ],
)
async def test_each_reading_tool_asks_for_one_page(
    tool: str,
    arguments: dict[str, Any],
    path: str,
    answer: dict[str, Any],
    connect: Connect,
    api: FakeApi,
) -> None:
    api.answer = httpx.Response(200, json=answer)

    result = await use(connect, tool, arguments)

    (request,) = api.requests
    assert request.method == "GET"
    assert str(request.url) == f"http://api.test/api/v1{path}"
    first = next(name for name in answer if name != "ready")
    if isinstance(answer[first], list):
        assert len(result[first]) == len(answer[first])


@pytest.mark.anyio
@pytest.mark.parametrize(
    ("tool", "arguments", "path", "body", "answer"),
    [
        (
            "add_to_pantry",
            {"items": [{"name": "leeks", "quantity": 2, "expires_on": "2026-12-30"}]},
            "/me/pantry/items",
            {
                "items": [
                    {
                        "name": "leeks",
                        "quantity": 2.0,
                        "unit": None,
                        "expires_on": "2026-12-30",
                        "frozen": False,
                    }
                ]
            },
            {"items": [FOOD]},
        ),
        (
            "plan_meal",
            {"slug": "lentil-soup", "day": "2026-12-30"},
            "/me/meal-plan/entries",
            {"slug": "lentil-soup", "day": "2026-12-30", "slot": "dinner", "servings": None},
            MEAL,
        ),
        (
            "keep_shopping_list",
            {"name": "Friday", "recipes": [{"slug": "lentil-soup"}]},
            "/me/shopping-lists/from-basket",
            {
                "name": "Friday",
                "recipes": [{"slug": "lentil-soup", "servings": None}],
                "use_pantry": True,
            },
            SHOPPING,
        ),
        (
            "write_in_journal",
            {"slug": "lentil-soup", "cooked_on": "2026-12-28", "rating": 4, "note": "Good."},
            "/me/journal",
            {
                "slug": "lentil-soup",
                "cooked_on": "2026-12-28",
                "rating": 4,
                "note": "Good.",
                "next_time": "",
            },
            ENTRY,
        ),
    ],
)
async def test_each_adding_tool_sends_only_what_was_said(
    tool: str,
    arguments: dict[str, Any],
    path: str,
    body: dict[str, Any],
    answer: dict[str, Any],
    connect: Connect,
    api: FakeApi,
) -> None:
    api.answer = httpx.Response(201, json=answer)

    await use(connect, tool, arguments)

    (request,) = api.requests
    assert (request.method, request.url.path) == ("POST", f"/api/v1{path}")
    assert json.loads(request.content) == body


@pytest.mark.anyio
async def test_a_recipe_is_kept_without_any_answer(connect: Connect, api: FakeApi) -> None:
    api.answer = httpx.Response(204)

    kept = await use(connect, "keep_recipe", {"slug": "lentil-soup"})

    assert kept == {"slug": "lentil-soup"}
    assert (api.requests[0].method, api.requests[0].url.path) == (
        "PUT",
        "/api/v1/me/favorites/lentil-soup",
    )


@pytest.mark.anyio
async def test_a_refused_recipe_is_not_said_to_be_kept(connect: Connect, api: FakeApi) -> None:
    api.answer = httpx.Response(404, json={"error": {"code": "not_found"}})

    async with connect() as client:
        result = await client.call_tool("keep_recipe", {"slug": "nothing"})

    assert result.is_error
    assert "Nothing public has this name" in str(result.content)


@pytest.mark.anyio
async def test_a_line_is_ticked_and_nothing_else_changes(connect: Connect, api: FakeApi) -> None:
    api.answer = httpx.Response(200, json=LINE | {"bought": True})

    line = await use(connect, "tick_shopping_item", {"list_id": ID, "item_id": ID})

    assert line["bought"] is True
    (request,) = api.requests
    path = f"/api/v1/me/shopping-lists/{ID}/items/{ID}"
    assert (request.method, request.url.path) == ("PATCH", path)
    assert json.loads(request.content) == {"bought": True}
