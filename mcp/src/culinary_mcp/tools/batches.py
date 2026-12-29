"""Tools to cook once and eat on several days."""

from datetime import date
from typing import Annotated, Any

from mcp.server import MCPServer
from pydantic import Field

from culinary_mcp.answers.batches import BatchPlan
from culinary_mcp.answers.household import MealPlan, Slot
from culinary_mcp.api_client import CulinaryApi
from culinary_mcp.tools.annotations import ADDS, READS
from culinary_mcp.tools.recipes import Slug

Dishes = Annotated[
    list[Slug], Field(min_length=1, max_length=3, description="Several dishes take turns.")
]
People = Annotated[int, Field(ge=1, le=12, description="At each meal.")]
Meals = Annotated[int, Field(ge=2, le=8, description="In all, the first one included.")]
Days = Annotated[
    list[date] | None, Field(description="One for each meal. Without them, the site finds some.")
]


def add_batches(server: MCPServer, api: CulinaryApi) -> None:
    """Register the tools."""

    def write(
        slugs: list[str],
        cooked_on: date,
        people: int,
        meals: int,
        slot: str,
        days: list[date] | None,
    ) -> dict[str, Any]:
        return {
            "slugs": slugs,
            "cooked_on": cooked_on.isoformat(),
            "people": people,
            "meals": meals,
            "slot": slot,
            "days": [day.isoformat() for day in days] if days else None,
        }

    @server.tool(annotations=READS)
    async def plan_batch(
        slugs: Dishes,
        cooked_on: date,
        people: People,
        meals: Meals = 4,
        slot: Slot = "dinner",
        days: Days = None,
    ) -> BatchPlan:
        """Spread one cooking over the free days of the person, without planning anything.

        Say which portions go in the fridge and which in the freezer on the day of the cooking.
        Never propose a longer delay than this answer. A raw dish is refused.
        """
        body = write(slugs, cooked_on, people, meals, slot, days)
        return await api.post(BatchPlan, "/me/meal-plan/batches/preview", body)

    @server.tool(annotations=ADDS)
    async def keep_batch(
        slugs: Dishes,
        cooked_on: date,
        people: People,
        meals: Meals = 4,
        slot: Slot = "dinner",
        days: Days = None,
    ) -> MealPlan:
        """Put the meals of one cooking in the week, once the person has agreed to them."""
        body = write(slugs, cooked_on, people, meals, slot, days)
        return await api.post(MealPlan, "/me/meal-plan/batches", body)
