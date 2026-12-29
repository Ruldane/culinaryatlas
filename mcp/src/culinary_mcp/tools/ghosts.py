"""Tools of the recipe without its name."""

from typing import Annotated

from mcp.server import MCPServer
from pydantic import Field

from culinary_mcp.answers.ghosts import Ghost, GhostPage, GuessAnswer
from culinary_mcp.api_client import CulinaryApi
from culinary_mcp.tools.annotations import ADDS, READS

PATH = "/me/ghost"


def add_ghosts(server: MCPServer, api: CulinaryApi) -> None:
    """Register the tools."""

    @server.tool(annotations=READS)
    async def get_ghost_recipe() -> GhostPage:
        """Read the recipe that waits for a name, its clues so far, and the person's score."""
        return await api.get(GhostPage, PATH)

    @server.tool(annotations=ADDS)
    async def meet_ghost_recipe() -> Ghost:
        """Start the game: a recipe of the site without its name, and a first clue.

        The person plays. Give them the clue, and let them guess.
        """
        return await api.post(Ghost, PATH, {})

    @server.tool(annotations=ADDS)
    async def ask_ghost_clue() -> Ghost:
        """Show one more clue."""
        return await api.post(Ghost, f"{PATH}/clue", {})

    @server.tool(annotations=ADDS)
    async def guess_ghost_recipe(
        title: Annotated[str, Field(min_length=1, max_length=120)],
    ) -> GuessAnswer:
        """Say the name that the person thinks of."""
        return await api.post(GuessAnswer, f"{PATH}/guess", {"title": title})

    @server.tool(annotations=ADDS)
    async def release_ghost_recipe() -> Ghost:
        """End the game when the person gives up. The recipe says its name."""
        return await api.post(Ghost, f"{PATH}/give-up", {})
