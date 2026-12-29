"""The exact list of what the server offers, and the routes of the API behind it."""

import json
from pathlib import Path
from typing import get_args

import pytest

from culinary_mcp.answers import household
from culinary_mcp.tools import assistant, discovery, housekeeping
from tests.test_tools import Connect

CONTRACT = Path(__file__).parents[2] / "contracts" / "openapi.json"
TOOLS = {
    "get_service_status",
    "search_recipes",
    "list_cuisines",
    "match_ingredients",
    "get_recipe",
    "list_gestures",
    "explain_gesture",
    "share_with_child",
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
    "tick_shopping_item",
    "keep_receipt",
    "cost_dish",
    "plan_batch",
    "keep_batch",
    "get_family_book",
    "add_to_family_book",
    "rescue_dish",
    "tell_family_recipe",
    "keep_family_recipe",
    "list_shops",
    "add_shop",
    "estimate_basket",
    "note_shop_prices",
    "search_shop_prices",
    "get_price_search",
    "get_home",
    "get_reminders",
    "list_dinner_votes",
    "start_dinner_vote",
    "vote_for_dinner",
}
# None of them can publish, send, or delete.
CHANGING = {
    "start_dinner_vote",
    "vote_for_dinner",
    "add_shop",
    "note_shop_prices",
    "search_shop_prices",
    "add_to_pantry",
    "plan_meal",
    "keep_shopping_list",
    "write_in_journal",
    "keep_recipe",
    "tick_shopping_item",
    "keep_receipt",
    "keep_batch",
    "add_to_family_book",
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
        "me/home",
        "me/reminders",
        "me/home/votes",
        "me/shops",
        "assistant/price-searches/{search_id}",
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
        "me/home/votes",
        "me/home/votes/{vote_id}/ballot",
        "me/shops",
        "me/shops/{shop_id}/estimate",
        "me/shops/{shop_id}/prices",
        "assistant/price-searches",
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
