"""Tools of the search for a lost dish."""

from typing import Annotated
from uuid import UUID

from mcp.server import MCPServer
from pydantic import Field

from culinary_mcp.answers.memories import MemoryRound
from culinary_mcp.api_client import CulinaryApi
from culinary_mcp.tools.annotations import ASKS, READS


def add_memories(server: MCPServer, api: CulinaryApi) -> None:
    """Register the tools."""

    @server.tool(annotations=ASKS)
    async def find_lost_dish(
        memory: Annotated[
            str,
            Field(min_length=20, max_length=3000, description="In the words of the person."),
        ],
    ) -> MemoryRound:
        """Look for the dish of a memory. Read the round until it is over, then its questions."""
        return await api.post(MemoryRound, "/assistant/memories", {"memory": memory})

    @server.tool(annotations=ASKS)
    async def answer_lost_dish(
        round_id: UUID,
        answers: Annotated[
            list[Annotated[str, Field(max_length=500)]],
            Field(
                min_length=1,
                max_length=3,
                description="Those of the person, one for each question, in order. "
                "Empty when nothing comes back.",
            ),
        ],
    ) -> MemoryRound:
        """Give the answers of the person. They start the next round, four at most."""
        path = f"/assistant/memories/{round_id}/answers"
        return await api.post(MemoryRound, path, {"answers": answers})

    @server.tool(annotations=READS)
    async def get_lost_dish(round_id: UUID) -> MemoryRound:
        """Read a round. Ask again after a few seconds until its status is final."""
        return await api.get(MemoryRound, f"/assistant/memories/{round_id}")
