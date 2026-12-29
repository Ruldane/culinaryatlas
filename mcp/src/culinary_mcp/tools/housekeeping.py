"""Tools that add to the kitchen of a person. None of them deletes."""

from datetime import date
from typing import Annotated, Literal
from uuid import UUID

from mcp.server import MCPServer
from pydantic import BaseModel, Field

from culinary_mcp.answers.household import (
    JournalEntry,
    KeptRecipe,
    Meal,
    Pantry,
    ShoppingItem,
    ShoppingList,
    Slot,
)
from culinary_mcp.api_client import CulinaryApi
from culinary_mcp.tools.annotations import ADDS
from culinary_mcp.tools.ideas import Dishes, Servings
from culinary_mcp.tools.recipes import Slug

Unit = Literal[
    "g",
    "kg",
    "ml",
    "l",
    "tsp",
    "tbsp",
    "cup",
    "oz",
    "lb",
    "clove",
    "slice",
    "sprig",
    "bunch",
    "can",
]
Words = Annotated[str, Field(max_length=1000, description="Of the person. Empty: nothing said.")]


class PantryFood(BaseModel):
    """Something at home. Give a unit only with a quantity."""

    name: Annotated[str, Field(min_length=1, max_length=60)]
    quantity: Annotated[float | None, Field(gt=0, le=100_000)] = None
    unit: Unit | None = None
    expires_on: Annotated[
        date | None, Field(description="The date that the person read on it. Never guess it.")
    ] = None
    frozen: Annotated[bool, Field(description="It is in the freezer.")] = False


def add_housekeeping(server: MCPServer, api: CulinaryApi) -> None:
    """Register the tools."""

    @server.tool(annotations=ADDS)
    async def add_to_pantry(
        items: Annotated[list[PantryFood], Field(min_length=1, max_length=50)],
    ) -> Pantry:
        """Add what the person has at home. What is there already grows."""
        body = {"items": [item.model_dump(mode="json") for item in items]}
        return await api.post(Pantry, "/me/pantry/items", body)

    @server.tool(annotations=ADDS)
    async def plan_meal(
        slug: Slug, day: date, slot: Slot = "dinner", servings: Servings | None = None
    ) -> Meal:
        """Put a recipe in the week of the person. Without servings, their household counts."""
        body = {"slug": slug, "day": day.isoformat(), "slot": slot, "servings": servings}
        return await api.post(Meal, "/me/meal-plan/entries", body)

    @server.tool(annotations=ADDS)
    async def keep_shopping_list(
        name: Annotated[str, Field(min_length=1, max_length=80)],
        recipes: Dishes,
        use_pantry: Annotated[bool, Field(description="Take away what is at home.")] = True,
    ) -> ShoppingList:
        """Make a shopping list for some recipes, for the person to tick in the shop."""
        dishes = [recipe.model_dump() for recipe in recipes]
        body = {"name": name, "recipes": dishes, "use_pantry": use_pantry}
        return await api.post(ShoppingList, "/me/shopping-lists/from-basket", body)

    @server.tool(annotations=ADDS)
    async def tick_shopping_item(
        list_id: UUID,
        item_id: Annotated[UUID, Field(description="As get_shopping_list gives it.")],
        bought: Annotated[bool, Field(description="False takes the tick back.")] = True,
    ) -> ShoppingItem:
        """Tick a line when the person says that they have it. Their home sees it at once."""
        path = f"/me/shopping-lists/{list_id}/items/{item_id}"
        return await api.patch(ShoppingItem, path, {"bought": bought})

    @server.tool(annotations=ADDS)
    async def keep_recipe(slug: Slug) -> KeptRecipe:
        """Add a recipe to the favorites of the person."""
        await api.put(f"/me/favorites/{slug}")
        return KeptRecipe(slug=slug)

    @server.tool(annotations=ADDS)
    async def write_in_journal(
        slug: Slug,
        cooked_on: Annotated[date, Field(description="Not in the future.")],
        rating: Annotated[int | None, Field(ge=1, le=5)] = None,
        note: Words = "",
        next_time: Words = "",
    ) -> JournalEntry:
        """Write a dish that the person really cooked in their journal, in their words."""
        body = {
            "slug": slug,
            "cooked_on": cooked_on.isoformat(),
            "rating": rating,
            "note": note,
            "next_time": next_time,
        }
        return await api.post(JournalEntry, "/me/journal", body)
