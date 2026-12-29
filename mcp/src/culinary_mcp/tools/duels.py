"""Tools of the duels."""

from datetime import date
from typing import Annotated
from uuid import UUID

from mcp.server import MCPServer
from pydantic import Field

from culinary_mcp.answers.duels import Duel, Duels
from culinary_mcp.api_client import CulinaryApi
from culinary_mcp.tools.annotations import ADDS, READS
from culinary_mcp.tools.recipes import Slug


def add_duels(server: MCPServer, api: CulinaryApi) -> None:
    """Register the tools."""

    @server.tool(annotations=READS)
    async def list_duels() -> Duels:
        """List the duels between two dishes, and whether the person can vote."""
        return await api.get(Duels, "/duels")

    @server.tool(annotations=ADDS)
    async def start_duel(
        left: Slug,
        right: Slug,
        closes_on: Annotated[date, Field(description="The last day, in 3 to 90 days.")],
    ) -> Duel:
        """Put two public recipes face to face, such as two versions of one dish.

        Everyone who has an account sees the duel, without the name of who proposed it.
        """
        body = {"left": left, "right": right, "closes_on": closes_on.isoformat()}
        return await api.post(Duel, "/duels", body)

    @server.tool(annotations=ADDS)
    async def vote_in_duel(duel_id: UUID, slug: Slug) -> Duel:
        """Vote for the dish that the person prefers. Ask them: never choose for them."""
        return await api.post(Duel, f"/duels/{duel_id}/vote", {"slug": slug})
