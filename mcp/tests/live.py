"""A whole session against a running site, for the browser tests: `python -m tests.live`.

It starts the server as a client does, and prints what it learned as JSON.
"""

import json
import os
import sys
import time
from datetime import UTC, datetime, timedelta
from functools import partial
from typing import Any

import anyio
from mcp import Client
from mcp.client.stdio import StdioServerParameters, stdio_client

from tests.live_household import keep_house


async def _use(client: Client, tool: str, **arguments: Any) -> Any:  # noqa: ANN401
    result = await client.call_tool(tool, arguments)
    if result.is_error:
        raise SystemExit(f"{tool}: {result.content}")
    return result.structured_content


async def _wonders(client: Client, slug: str) -> dict[str, Any]:
    """Use each of the little wonders once, as a person would ask for it."""
    serve_at = (datetime.now(UTC) + timedelta(hours=5)).isoformat()
    dinner = await _use(client, "plan_shared_dinner", slug=slug, serve_at=serve_at)
    card = await _use(client, "write_postcard", slug=slug, to="Rose", words="Think of us.")
    today = datetime.now(UTC).date()
    await _use(client, "start_world_journey", today=today.isoformat())
    journey = await _use(client, "cook_journey_stop", slug=slug, cooked_on=today.isoformat())
    duels = await _use(client, "list_duels")
    weather = await _use(client, "cook_for_weather", temperature=8, sky="rain", month=11)
    evening = await _use(
        client,
        "open_restaurant",
        name="Chez Rose",
        opens_at=serve_at,
        seats=4,
        coin="songs",
        dishes=[{"slug": slug, "price": 2}],
    )
    ghost = await _use(client, "meet_ghost_recipe")
    guess = await _use(client, "guess_ghost_recipe", title="A shoe")
    capsule = await _use(
        client,
        "seal_capsule",
        to="Rose",
        words="Salt the potatoes first.",
        opens_on=(today + timedelta(days=30)).isoformat(),
        slug=slug,
    )
    past = await _use(client, "travel_in_time", country="ES", year=1400)
    case = await _use(client, "find_lost_dish", memory="My aunt cut thick wedges of potato.")
    deadline = time.monotonic() + 30
    while case["status"] in ("queued", "running") and time.monotonic() < deadline:
        await anyio.sleep(1)
        case = await _use(client, "get_lost_dish", round_id=case["id"])
    return {
        "lost_dish": case["answer"]["guesses"][0]["name"],
        "dinner": dinner["link"],
        "card": card["link"],
        "cooked": journey["journey"]["cooked"],
        "duels": isinstance(duels["items"], list),
        "weather": len(weather["countries"]),
        "restaurant": evening["link"],
        "ghost": [len(ghost["clues"]), ghost["recipe"], guess["answer"]],
        "capsule": capsule["link"],
        "past": [food["name"] for food in past["missing"]],
    }


async def main() -> None:
    """Search, read a recipe, and have it adapted."""
    parameters = StdioServerParameters(
        command=sys.executable, args=["-m", "culinary_mcp.server"], env=dict(os.environ)
    )
    async with Client(stdio_client(parameters)) as client:
        found = await _use(client, "search_recipes", query="potato tortilla")
        slug = found["items"][0]["slug"]
        recipe = await _use(client, "get_recipe", slug=slug)
        matches = await _use(client, "match_ingredients", have=["eggs", "potatoes"])
        run = await _use(client, "request_adaptation", slug=slug, change="without eggs")
        wonders = await _wonders(client, slug)
        household = await keep_house(partial(_use, client), slug)
        deadline = time.monotonic() + 30
        while run["status"] in ("queued", "running") and time.monotonic() < deadline:
            await anyio.sleep(1)
            run = await _use(client, "get_assistant_run", run_id=run["id"])
    adapted = run["answer"]["recipe"]
    print(
        json.dumps(
            {
                "slug": slug,
                "title": recipe["title"],
                "matches": len(matches["items"]),
                "status": run["status"],
                "adapted": adapted["title"],
                "origin": adapted["origin"],
                "wonders": wonders,
                "household": household,
            }
        )
    )


if __name__ == "__main__":
    anyio.run(main)
