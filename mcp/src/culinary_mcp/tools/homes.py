"""Tools of the shared home. Inviting, joining and leaving stay on the site."""

from datetime import date
from typing import Annotated
from uuid import UUID

from mcp.server import MCPServer
from pydantic import Field

from culinary_mcp.answers.homes import DinnerVote, DinnerVotes, MyHome
from culinary_mcp.api_client import CulinaryApi
from culinary_mcp.tools.annotations import ADDS, READS
from culinary_mcp.tools.recipes import Slug


def add_homes(server: MCPServer, api: CulinaryApi) -> None:
    """Register the tools."""

    @server.tool(annotations=READS)
    async def get_home() -> MyHome:
        """Say who shares the pantry, the meals and the shopping lists with the person.

        What you add there with the other tools, all of them see.
        """
        return await api.get(MyHome, "/me/home")

    @server.tool(annotations=READS)
    async def list_dinner_votes() -> DinnerVotes:
        """List the latest votes of the home. The counts are there once a vote is over."""
        return await api.get(DinnerVotes, "/me/home/votes")

    @server.tool(annotations=ADDS)
    async def start_dinner_vote(
        day: Annotated[date, Field(description="The day of the meal.")],
        slugs: Annotated[
            list[Slug], Field(max_length=4, description="2 to 4 dishes. Empty: the site takes 3.")
        ] = [],  # noqa: B006 - it is never changed
        minutes: Annotated[int, Field(ge=5, le=2880, description="Time to answer.")] = 120,
    ) -> DinnerVote:
        """Ask everyone at home to choose a dish. Each one has a line in their news."""
        body = {"slugs": slugs, "day": day.isoformat(), "minutes": minutes}
        return await api.post(DinnerVote, "/me/home/votes", body)

    @server.tool(annotations=ADDS)
    async def vote_for_dinner(vote_id: UUID, slug: Slug) -> DinnerVote:
        """Vote for the dish that the person wants. Ask them: never choose for them."""
        return await api.post(DinnerVote, f"/me/home/votes/{vote_id}/ballot", {"slug": slug})
