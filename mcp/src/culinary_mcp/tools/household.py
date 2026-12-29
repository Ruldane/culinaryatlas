"""Tools that read the kitchen of a person: pantry, meals, lists, journal and passport."""

from datetime import date
from typing import Annotated
from uuid import UUID

from mcp.server import MCPServer
from pydantic import Field

from culinary_mcp.answers.household import (
    Favorites,
    Journal,
    MealPlan,
    NextBuys,
    Pantry,
    Passport,
    Reminders,
    ShoppingList,
    ShoppingLists,
    Suggestions,
    WastePlan,
)
from culinary_mcp.api_client import CulinaryApi
from culinary_mcp.tools.annotations import READS
from culinary_mcp.tools.recipes import Slug


def add_household(server: MCPServer, api: CulinaryApi) -> None:
    """Register the tools."""

    @server.tool(annotations=READS)
    async def get_pantry() -> Pantry:
        """List what the person has at home, what must be used first at the top."""
        return await api.get(Pantry, "/me/pantry/items")

    @server.tool(annotations=READS)
    async def get_reminders(
        today: Annotated[date, Field(description="Today, for the person.")],
    ) -> Reminders:
        """Say what to soak, thaw or marinate before the meals of the next ten days."""
        return await api.get(Reminders, "/me/reminders", {"today": today.isoformat()})

    @server.tool(annotations=READS)
    async def plan_against_waste(
        start: Annotated[date, Field(description="Today, for the person.")],
        days: Annotated[int, Field(ge=1, le=14)] = 7,
    ) -> WastePlan:
        """Propose dinners that use first what expires first. Nothing enters the plan."""
        params = {"start": start.isoformat(), "days": days}
        return await api.get(WastePlan, "/me/ideas/waste", params)

    @server.tool(annotations=READS)
    async def find_next_buys() -> NextBuys:
        """Find the single foods that would open the most recipes with this pantry."""
        return await api.get(NextBuys, "/me/ideas/next-buys")

    @server.tool(annotations=READS)
    async def read_cooking_journal(slug: Slug | None = None, before: UUID | None = None) -> Journal:
        """Read what the person cooked and noted, for one recipe or for all."""
        params = {"slug": slug, "before": str(before) if before else None}
        return await api.get(Journal, "/me/journal", params)

    @server.tool(annotations=READS)
    async def get_passport() -> Passport:
        """Read the countries that the person has cooked, and dishes to go further."""
        return await api.get(Passport, "/me/passport")

    @server.tool(annotations=READS)
    async def get_meal_plan(
        start: date, end: Annotated[date, Field(description="At most 35 days later.")]
    ) -> MealPlan:
        """Read the meals that the person planned, both days included."""
        params = {"start": start.isoformat(), "end": end.isoformat()}
        return await api.get(MealPlan, "/me/meal-plan", params)

    @server.tool(annotations=READS)
    async def list_shopping_lists() -> ShoppingLists:
        """List the shopping lists of the person."""
        return await api.get(ShoppingLists, "/me/shopping-lists")

    @server.tool(annotations=READS)
    async def get_shopping_list(list_id: UUID) -> ShoppingList:
        """Read one shopping list."""
        return await api.get(ShoppingList, f"/me/shopping-lists/{list_id}")

    @server.tool(annotations=READS)
    async def list_favorites(
        cursor: Annotated[str | None, Field(max_length=300)] = None,
    ) -> Favorites:
        """List the recipes that the person keeps."""
        return await api.get(Favorites, "/me/favorites", {"cursor": cursor})

    @server.tool(annotations=READS)
    async def get_suggestions() -> Suggestions:
        """Suggest recipes, each with its reason."""
        return await api.get(Suggestions, "/me/suggestions")
