"""Tools of the journey around the world."""

from datetime import date
from typing import Annotated

from mcp.server import MCPServer
from pydantic import Field

from culinary_mcp.answers.journeys import JourneyPage
from culinary_mcp.api_client import CulinaryApi
from culinary_mcp.tools.annotations import ADDS, READS
from culinary_mcp.tools.recipes import Slug

PATH = "/me/journey"


def add_journeys(server: MCPServer, api: CulinaryApi) -> None:
    """Register the tools."""

    @server.tool(annotations=READS)
    async def get_world_journey() -> JourneyPage:
        """Say where the person is around the world in 80 dinners, and what to cook next.

        The private notes of the dinners are not here: they stay on the site.
        """
        return await api.get(JourneyPage, PATH)

    @server.tool(annotations=ADDS)
    async def start_world_journey(
        today: Annotated[date, Field(description="Today, where the person lives.")],
    ) -> JourneyPage:
        """Start the journey of the person. There is one at a time."""
        return await api.post(JourneyPage, PATH, {"started_on": today.isoformat()})

    @server.tool(annotations=ADDS)
    async def cook_journey_stop(
        slug: Slug,
        cooked_on: Annotated[date, Field(description="The day, not before the departure.")],
        rating: Annotated[int, Field(ge=1, le=5)] | None = None,
        note: Annotated[str, Field(max_length=1000)] = "",
    ) -> JourneyPage:
        """Write in the journal that the person cooked a dish of the road.

        Use it only when the person says that they cooked it.
        """
        body = {"slug": slug, "cooked_on": cooked_on.isoformat(), "rating": rating, "note": note}
        return await api.post(JourneyPage, f"{PATH}/dinners", body)
