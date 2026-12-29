"""Tools of the dinners that two distant kitchens cook together."""

from typing import Annotated
from uuid import UUID

from mcp.server import MCPServer
from pydantic import AwareDatetime, Field

from culinary_mcp.answers.dinners import DinnerCreated, PlannedDinners, Room
from culinary_mcp.api_client import CulinaryApi
from culinary_mcp.tools.annotations import ADDS, READS
from culinary_mcp.tools.recipes import Slug


def add_dinners(server: MCPServer, api: CulinaryApi) -> None:
    """Register the tools."""

    @server.tool(annotations=ADDS)
    async def plan_shared_dinner(
        slug: Slug,
        serve_at: Annotated[
            AwareDatetime,
            Field(description="When both sit down, with the time zone, in the next 60 days."),
        ],
    ) -> DinnerCreated:
        """Plan the same dish in two distant kitchens, with one clock.

        Nobody is invited by this tool: the person sends the link themself.
        """
        body = {"slug": slug, "serve_at": serve_at.isoformat()}
        return await api.post(DinnerCreated, "/me/dinners", body)

    @server.tool(annotations=READS)
    async def list_shared_dinners() -> PlannedDinners:
        """List the shared dinners that the person planned."""
        return await api.get(PlannedDinners, "/me/dinners")

    @server.tool(annotations=READS)
    async def get_shared_dinner(dinner_id: UUID) -> Room:
        """Read a shared dinner: its steps with their hours, and where each kitchen is."""
        return await api.get(Room, f"/me/dinners/{dinner_id}")

    @server.tool(annotations=ADDS)
    async def move_shared_dinner(
        dinner_id: UUID, minutes: Annotated[int, Field(ge=-120, le=120)]
    ) -> Room:
        """Eat later, or earlier with a negative number. It changes for both kitchens."""
        return await api.post(Room, f"/me/dinners/{dinner_id}/move", {"minutes": minutes})
