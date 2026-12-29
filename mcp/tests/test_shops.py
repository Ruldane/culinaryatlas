"""F47 over MCP: the program looks online with its own tools, and notes what it read."""

import json
from typing import Any

import httpx2 as httpx
import pytest

from tests.conftest import FakeApi
from tests.test_tools import Connect, use

ID = "0198c0de-0000-7000-8000-000000000047"
SHOP = {"id": ID, "name": "Corner Market", "place": "Lyon", "country": "FR", "currency": "EUR"}
PRICE: dict[str, Any] = {
    "food": "flour",
    "price": 1.2,
    "quantity": 1.0,
    "unit": "kg",
    "source": "https://shop.example/flour",
}
SEEN = {
    "id": ID,
    "product": "Wheat flour",
    "price": "1.2",
    "quantity": "1",
    "unit": "kg",
    "loose": False,
    "basis": "shop",
    "source": "https://shop.example/flour",
    "found_by": "program",
    "found_on": "2026-12-29T10:00:00Z",
    "old": False,
}
ESTIMATE = {
    "shop": SHOP,
    "total": "1.2",
    "used": "0.48",
    "foods": [
        {
            "name": "flour",
            "needed": "400 g",
            "packs": 1,
            "cost": "1.2",
            "used": "0.48",
            "rough": False,
            "price": SEEN,
        }
    ],
    "missing": [{"name": "eggs", "needed": "6"}],
}
SEARCH = {
    "id": ID,
    "shop_id": ID,
    "status": "queued",
    "error": None,
    "asked": ["eggs"],
    "found": [],
    "not_found": [],
}
DISHES = {"recipes": [{"slug": "pancakes", "servings": 4}]}


@pytest.mark.anyio
async def test_the_estimate_says_what_is_left_to_find(connect: Connect, api: FakeApi) -> None:
    api.answer = httpx.Response(200, json=ESTIMATE)

    answer = await use(connect, "estimate_basket", {"shop_id": ID} | DISHES)

    assert (answer["total"], answer["missing"]) == ("1.2", [{"name": "eggs", "needed": "6"}])
    assert answer["shop"]["currency"] == "EUR"
    (request,) = api.requests
    assert request.url.path == f"/api/v1/me/shops/{ID}/estimate"
    assert json.loads(request.content) == DISHES | {"use_pantry": True}


@pytest.mark.anyio
async def test_a_price_is_noted_with_its_page(connect: Connect, api: FakeApi) -> None:
    api.answer = httpx.Response(200, json={"noted": ["flour"], "kept": []})

    answer = await use(connect, "note_shop_prices", {"shop_id": ID, "prices": [PRICE]})

    assert answer == {"noted": ["flour"], "kept": []}
    (sent,) = json.loads(api.requests[0].content)["prices"]
    assert sent == PRICE | {"loose": False, "product": "", "basis": "shop"}


@pytest.mark.anyio
async def test_a_price_without_its_page_never_leaves(connect: Connect, api: FakeApi) -> None:
    alone = {name: value for name, value in PRICE.items() if name != "source"}

    async with connect() as client:
        for price in (alone, PRICE | {"source": "http://shop.example/"}):
            refused = await client.call_tool("note_shop_prices", {"shop_id": ID, "prices": [price]})
            assert refused.is_error

    assert api.requests == []


@pytest.mark.anyio
@pytest.mark.parametrize(
    ("tool", "arguments", "method", "path", "body", "answer"),
    [
        ("list_shops", {}, "GET", "/me/shops", None, {"items": [SHOP], "can_search": True}),
        (
            "add_shop",
            {"name": "Corner Market", "country": "FR", "currency": "EUR"},
            "POST",
            "/me/shops",
            {"name": "Corner Market", "place": "", "country": "FR", "currency": "EUR"},
            SHOP,
        ),
        (
            "search_shop_prices",
            {"shop_id": ID} | DISHES,
            "POST",
            "/assistant/price-searches",
            {"shop_id": ID, "basket": DISHES | {"use_pantry": True}},
            SEARCH,
        ),
        (
            "get_price_search",
            {"search_id": ID},
            "GET",
            f"/assistant/price-searches/{ID}",
            None,
            SEARCH,
        ),
    ],
)
async def test_each_tool_asks_its_route(
    connect: Connect,
    api: FakeApi,
    tool: str,
    arguments: dict[str, Any],
    method: str,
    path: str,
    body: Any,  # noqa: ANN401
    answer: dict[str, Any],
) -> None:
    api.answer = httpx.Response(200, json=answer)

    assert await use(connect, tool, arguments) == answer

    (request,) = api.requests
    assert (request.method, request.url.path) == (method, f"/api/v1{path}")
    assert (json.loads(request.content) if request.content else None) == body
