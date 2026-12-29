"""Tools of the capsules."""

from datetime import date
from typing import Annotated

from mcp.server import MCPServer
from pydantic import Field

from culinary_mcp.answers.capsules import Capsules, CapsuleSealed
from culinary_mcp.api_client import CulinaryApi
from culinary_mcp.tools.annotations import ADDS, READS
from culinary_mcp.tools.recipes import Slug


def add_capsules(server: MCPServer, api: CulinaryApi) -> None:
    """Register the tools."""

    @server.tool(annotations=ADDS)
    async def seal_capsule(
        to: Annotated[str, Field(min_length=1, max_length=40, description="A first name.")],
        words: Annotated[
            str,
            Field(
                min_length=1,
                max_length=4000,
                description="The words of the person, as they said them. Do not invent any.",
            ),
        ],
        opens_on: Annotated[date, Field(description="From tomorrow to 30 years from now.")],
        slug: Slug | None = None,
    ) -> CapsuleSealed:
        """Close words in a capsule that opens on a later day, with a dish if they wish.

        Ask before: once it is closed, nobody reads or changes it until its day. A voice can only
        be recorded on the site. The person sends the link themself.
        """
        body = {"to": to, "words": words, "opens_on": opens_on.isoformat(), "slug": slug}
        return await api.post(CapsuleSealed, "/me/capsules", body)

    @server.tool(annotations=READS)
    async def list_capsules() -> Capsules:
        """List the capsules of the person and their days, without what they say."""
        return await api.get(Capsules, "/me/capsules")
