"""Tools of the time machine."""

from typing import Annotated

from mcp.server import MCPServer
from pydantic import Field

from culinary_mcp.answers.timetravel import CountryThen, RecipeHistory
from culinary_mcp.api_client import CulinaryApi
from culinary_mcp.tools.annotations import READS
from culinary_mcp.tools.recipes import Slug


def add_timetravel(server: MCPServer, api: CulinaryApi) -> None:
    """Register the tools."""

    @server.tool(annotations=READS)
    async def travel_in_time(
        country: Annotated[
            str, Field(pattern="^[A-Z]{2}$", description="Two letters, such as IT. From search.")
        ],
        year: Annotated[int, Field(ge=1000, le=2000)],
    ) -> CountryThen:
        """Tell what a country could cook in a year, and which foods had not arrived yet."""
        return await api.get(CountryThen, f"/countries/{country}/time", {"year": year})

    @server.tool(annotations=READS)
    async def get_recipe_history(slug: Slug) -> RecipeHistory:
        """Tell which foods of a dish came from elsewhere, when, and which source says it."""
        return await api.get(RecipeHistory, f"/recipes/{slug}/time")
