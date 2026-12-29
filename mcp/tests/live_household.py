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
    line = shopping["items"][0]["id"]
    await use("tick_shopping_item", list_id=shopping["id"], item_id=line)
    kept = await use("get_shopping_list", list_id=shopping["id"])
    reminders = await use("get_reminders", today=day)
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
    home = await _live_together(use, day)
    batch = await _cook_once(use, slug, day)
    return (
        priced
        | home
        | batch
        | {
            "pantry": [item["name"] for item in pantry["items"]],
            "waste": isinstance(waste["ideas"], list),
            "plan": [meal["recipe"]["slug"] for meal in plan["items"]],
            "lists": [item["name"] for item in lists["items"]],
            "ticked": [item["bought"] for item in kept["items"] if item["id"] == line],
            "reminders": isinstance(reminders["items"], list),
            "journal": "Crisp." in [entry["note"] for entry in journal["items"]],
            "stamps": len(passport["stamps"]) > 0,
            "favorites": [recipe["slug"] for recipe in favorites["items"]],
            "ideas": all(
                isinstance(found["items"], list) for found in (buys, suggestions, cousins)
            ),
            "table": len(table["suits"]) > 0,
            "steps": len(timeline["steps"]) > 0,
            "basket": len(basket["lines"]) > 0,
        }
    )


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
    bought = {"name": food, "quantity": 1, "unit": "kg", "price": 3.1}
    receipt = await use("keep_receipt", shop_id=shop["id"], lines=[bought])
    dish = await use("cost_dish", shop_id=shop["id"], slug=slug)
    return {
        "shop": [known["name"], known["currency"]],
        "priced": [estimate["foods"][0]["price"]["found_by"], float(estimate["total"]) > 0],
        "searched": search["status"],
        "receipt": [receipt["added"] == [food], receipt["priced"] == [food]],
        "dish": [float(dish["dish"]) > 0, food in [one["name"] for one in dish["foods"]]],
    }


async def _live_together(use: Use, day: str) -> dict[str, Any]:
    """Ask the home, which has one person, and vote: the last voice ends it."""
    home = (await use("get_home"))["home"]
    vote = await use("start_dinner_vote", day=day)
    asked = [dish["recipe"]["slug"] for dish in vote["dishes"]]
    done = await use("vote_for_dinner", vote_id=vote["id"], slug=asked[0])
    (seen,) = (await use("list_dinner_votes"))["items"]
    return {"home": home["name"], "vote": [len(asked), seen["winner"] == done["mine"]]}


async def _cook_once(use: Use, slug: str, day: str) -> dict[str, Any]:
    """Spread one pot over some evenings, as the site proposes it."""
    wanted = {"slugs": [slug], "cooked_on": day, "people": 2, "meals": 3}
    plan = await use("plan_batch", **wanted)
    days = [meal["day"] for meal in plan["meals"]]
    kept = await use("keep_batch", **wanted, days=days)
    gesture = await use("explain_gesture", gesture="simmer")
    shared = await use("share_with_child", slug=slug)
    book = await use("add_to_family_book", slugs=[slug], title="Ours")
    return {
        "batch": [plan["dishes"][0]["servings"], [one["day"] for one in kept["items"]] == days],
        "book": [one["slug"] for one in book["recipes"]] == [slug],
        "lessons": [gesture["name"], len(shared["steps"]) > 0],
    }
