"""F52 and F53: a receipt that the program read, and the price of a plate."""

import json

import httpx2 as httpx
import pytest

from tests.conftest import FakeApi
from tests.test_tools import Connect, use

SHOP_ID = "0198c0de-0000-7000-8000-000000000047"
SHOP = {"id": SHOP_ID, "name": "Market", "place": "", "country": "FR", "currency": "EUR"}


@pytest.mark.anyio
async def test_a_receipt_is_kept_as_the_person_confirmed_it(connect: Connect, api: FakeApi) -> None:
    api.answer = httpx.Response(201, json={"added": ["milk"], "priced": ["milk"]})
    line = {"name": "milk", "product": "LAIT 1L", "packs": 2, "quantity": 1, "unit": "l"}

    kept = await use(
        connect,
        "keep_receipt",
        {"shop_id": SHOP_ID, "day": "2026-12-28", "lines": [line | {"price": 2.3}]},
    )

    assert kept == {"added": ["milk"], "priced": ["milk"]}
    (request,) = api.requests
    assert (request.method, request.url.path) == ("POST", "/api/v1/me/receipts")
    assert json.loads(request.content) == {
        "shop_id": SHOP_ID,
        "day": "2026-12-28",
        "lines": [line | {"quantity": 1.0, "price": 2.3, "loose": False, "frozen": False}],
    }


@pytest.mark.anyio
async def test_a_plate_says_what_it_does_not_count(connect: Connect, api: FakeApi) -> None:
    api.answer = httpx.Response(
        200,
        json={
            "shop": SHOP,
            "servings": 4,
            "dish": "8.40",
            "plate": "2.10",
            "foods": [{"name": "chicken", "cost": "8.40", "rough": False, "old": False}],
            "missing": [{"name": "saffron", "needed": "1 g"}],
            "staples": ["salt"],
        },
    )

    cost = await use(connect, "cost_dish", {"shop_id": SHOP_ID, "slug": "tagine", "servings": 4})

    assert (cost["plate"], cost["missing"][0]["name"]) == ("2.10", "saffron")
    (request,) = api.requests
    assert str(request.url).endswith(f"/me/shops/{SHOP_ID}/plates/tagine?servings=4")
