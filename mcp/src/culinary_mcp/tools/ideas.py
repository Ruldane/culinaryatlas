"""Tools that arrange public recipes: a table, a clock, cousins and a basket."""

from typing import Annotated

from mcp.server import MCPServer
from pydantic import BaseModel, Field

from culinary_mcp.answers.ideas import BasketAnswer, Cousins, TableAnswer, Timeline
from culinary_mcp.api_client import CulinaryApi
from culinary_mcp.tools.annotations import READS
from culinary_mcp.tools.discovery import Food, Group
from culinary_mcp.tools.recipes import Slug

Servings = Annotated[int, Field(ge=1, le=100)]


class Guest(BaseModel):
    """What one guest does not eat. Their name is not needed: do not send it."""

    groups: list[Group] = []
    foods: Annotated[list[Food], Field(max_length=30)] = []


class Dish(BaseModel):
    """A recipe, and for how many people."""

    slug: Slug
    servings: Servings | None = None


Dishes = Annotated[list[Dish], Field(min_length=1, max_length=30)]


def add_ideas(server: MCPServer, api: CulinaryApi) -> None:
    """Register the tools."""

    @server.tool(annotations=READS)
    async def set_table(
        guests: Annotated[list[Guest], Field(min_length=1, max_length=20)],
        max_minutes: Annotated[int | None, Field(gt=0, le=100_000)] = None,
    ) -> TableAnswer:
        """Find dishes for guests who do not eat the same things. Nothing is stored.

        With an allergy, the labels of the ingredients must still be read.
        """
        body = {"guests": [guest.model_dump() for guest in guests], "max_time": max_minutes}
        return await api.post(TableAnswer, "/ideas/table", body)

    @server.tool(annotations=READS)
    async def plan_timeline(
        slugs: Annotated[list[Slug], Field(min_length=1, max_length=5)],
    ) -> Timeline:
        """Order the steps of several dishes, so that all are hot together."""
        return await api.get(Timeline, "/ideas/timeline", {"slug": slugs})

    @server.tool(annotations=READS)
    async def find_cousins(slug: Slug) -> Cousins:
        """Find dishes of other countries that share the main foods of this one."""
        return await api.get(Cousins, f"/recipes/{slug}/cousins")

    @server.tool(annotations=READS)
    async def fill_basket(recipes: Dishes) -> BasketAnswer:
        """Add up what to buy for some recipes, by aisle. Nothing is stored."""
        body = {"recipes": [recipe.model_dump() for recipe in recipes], "use_pantry": False}
        return await api.post(BasketAnswer, "/basket", body)
