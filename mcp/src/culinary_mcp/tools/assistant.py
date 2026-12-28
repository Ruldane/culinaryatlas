"""Tools that ask the assistant of the platform."""

from typing import Annotated, Literal
from uuid import UUID

from mcp.server import MCPServer
from pydantic import Field

from culinary_mcp.api_client import CulinaryApi
from culinary_mcp.schemas import AssistantRun, RunStarted
from culinary_mcp.tools.annotations import ASKS, READS
from culinary_mcp.tools.recipes import Slug

Appliance = Literal[
    "oven", "stovetop", "microwave", "air_fryer", "slow_cooker", "pressure_cooker",
    "rice_cooker", "steamer", "grill",
]  # fmt: skip


def add_assistant(server: MCPServer, api: CulinaryApi) -> None:
    """Register the tools."""

    @server.tool(annotations=ASKS)
    async def request_adaptation(
        slug: Slug,
        change: Annotated[
            str, Field(min_length=2, max_length=1000, description="In the words of the person.")
        ],
        servings: Annotated[int | None, Field(ge=1, le=50)] = None,
        appliance: Appliance | None = None,
    ) -> RunStarted:
        """Ask for a new version of a public recipe. The original does not change.

        The result is private: only the person can save it, and nothing is published.
        """
        wanted = {"servings": servings, "appliance": appliance}
        body = {"question": change, "recipe": slug} | {
            name: value for name, value in wanted.items() if value is not None
        }
        return await api.post(RunStarted, "/assistant/runs", body)

    @server.tool(annotations=READS)
    async def get_assistant_run(run_id: UUID) -> AssistantRun:
        """Read a request of the person. Ask again after a few seconds until it is over."""
        return await api.get(AssistantRun, f"/assistant/runs/{run_id}")
