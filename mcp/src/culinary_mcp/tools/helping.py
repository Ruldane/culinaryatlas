"""Tools for a dish that goes wrong, and for a recipe that lives in someone's memory."""

from typing import Annotated
from uuid import UUID

from mcp.server import MCPServer
from pydantic import Field

from culinary_mcp.answers.helping import KitchenHelp, SavedDraft
from culinary_mcp.api_client import CulinaryApi
from culinary_mcp.tools.annotations import ADDS, ASKS, READS
from culinary_mcp.tools.recipes import Slug


def add_helping(server: MCPServer, api: CulinaryApi) -> None:
    """Register the tools."""

    @server.tool(annotations=ASKS)
    async def rescue_dish(
        slug: Slug,
        step: Annotated[int, Field(ge=1, le=60, description="Where it went wrong.")],
        problem: Annotated[
            str, Field(min_length=3, max_length=500, description="In the words of the person.")
        ],
    ) -> KitchenHelp:
        """Ask how to save a dish. Read the answer with get_kitchen_help."""
        body = {"slug": slug, "step": step, "problem": problem}
        return await api.post(KitchenHelp, "/assistant/rescues", body)

    @server.tool(annotations=ASKS)
    async def tell_family_recipe(
        story: Annotated[
            str, Field(min_length=20, max_length=6000, description="In the words of the person.")
        ],
    ) -> KitchenHelp:
        """Put a recipe that someone tells in order. Read it with get_kitchen_help."""
        return await api.post(KitchenHelp, "/assistant/told-recipes", {"story": story})

    @server.tool(annotations=READS)
    async def get_kitchen_help(request_id: UUID) -> KitchenHelp:
        """Read an answer. Ask again after a few seconds until its status is final."""
        return await api.get(KitchenHelp, f"/assistant/kitchen-help/{request_id}")

    @server.tool(annotations=ADDS)
    async def keep_family_recipe(request_id: UUID) -> SavedDraft:
        """Keep a told recipe as a private draft, once the person agrees. It is not published."""
        return await api.post(SavedDraft, f"/assistant/kitchen-help/{request_id}/save", {})
