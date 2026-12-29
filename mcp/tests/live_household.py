"""The part of the live session that uses the household of the person."""

import asyncio
from collections.abc import Awaitable, Callable
from datetime import UTC, datetime, timedelta
from typing import Any

Use = Callable[..., Awaitable[Any]]


async def keep_house(use: Use, slug: str) -> dict[str, Any]:
    """Fill a pantry, plan, shop, write and keep, then read it all back."""
    today = datetime.now(UTC).date()
    day, soon = today.isoformat(), (today + timedelta(days=2)).isoformat()
    await use("add_to_pantry", items=[{"name": "eggs", "quantity": 6, "expires_on": soon}])
    await use("plan_meal", slug=slug, day=day, servings=2)
    shopping = await use("keep_shopping_list", name="Friday", recipes=[{"slug": slug}])
    await use("write_in_journal", slug=slug, cooked_on=day, note="Crisp.")
    await use("keep_recipe", slug=slug)
    pantry = await use("get_pantry")
    waste = await use("plan_against_waste", start=day)
    plan = await use("get_meal_plan", start=day, end=day)
    lists = await use("list_shopping_lists")
    kept = await use("get_shopping_list", list_id=shopping["id"])
    journal = await use("read_cooking_journal", slug=slug)
    passport = await use("get_passport")
    favorites = await use("list_favorites")
    buys = await use("find_next_buys")
    suggestions = await use("get_suggestions")
    table = await use("set_table", guests=[{"groups": ["fish"]}])
    timeline = await use("plan_timeline", slugs=[slug])
    cousins = await use("find_cousins", slug=slug)
    basket = await use("fill_basket", recipes=[{"slug": slug}])
    priced = await _price(use, slug)
    return priced | {
        "pantry": [item["name"] for item in pantry["items"]],
        "waste": isinstance(waste["ideas"], list),
        "plan": [meal["recipe"]["slug"] for meal in plan["items"]],
        "lists": [item["name"] for item in lists["items"]],
        "to_buy": len(kept["items"]) > 0,
        "journal": "Crisp." in [entry["note"] for entry in journal["items"]],
        "stamps": len(passport["stamps"]) > 0,
        "favorites": [recipe["slug"] for recipe in favorites["items"]],
        "ideas": all(isinstance(found["items"], list) for found in (buys, suggestions, cousins)),
        "table": len(table["suits"]) > 0,
        "steps": len(timeline["steps"]) > 0,
        "basket": len(basket["lines"]) > 0,
    }


async def _price(use: Use, slug: str) -> dict[str, Any]:
    """Choose a shop, note a price that a page showed, and let the site look for the rest."""
    shop = await use("add_shop", name="Corner Market", country="FR", currency="EUR")
    (known,) = (await use("list_shops"))["items"]
    basket = {"shop_id": shop["id"], "recipes": [{"slug": slug}], "use_pantry": False}
    food = (await use("estimate_basket", **basket))["missing"][0]["name"]
    page = "https://shop.example/food"
    seen = {"food": food, "price": 2.35, "quantity": 1, "unit": "kg", "source": page}
    await use("note_shop_prices", shop_id=shop["id"], prices=[seen])
    estimate = await use("estimate_basket", **basket)
    search = await use("search_shop_prices", **basket)
    for _ in range(30):
        if search["status"] in ("succeeded", "failed"):
            break
        await asyncio.sleep(1)
        search = await use("get_price_search", search_id=search["id"])
    return {
        "shop": [known["name"], known["currency"]],
        "priced": [estimate["foods"][0]["price"]["found_by"], float(estimate["total"]) > 0],
        "searched": search["status"],
    }
