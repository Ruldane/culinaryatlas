"""Tools of the postcards."""

from typing import Annotated

from mcp.server import MCPServer
from pydantic import Field

from culinary_mcp.answers.postcards import PostcardCreated, Postcards
from culinary_mcp.api_client import CulinaryApi
from culinary_mcp.tools.annotations import ADDS, READS
from culinary_mcp.tools.recipes import Slug

Name = Annotated[str, Field(min_length=1, max_length=40)]


def add_postcards(server: MCPServer, api: CulinaryApi) -> None:
    """Register the tools."""

    @server.tool(annotations=ADDS)
    async def write_postcard(
        slug: Slug,
        to: Name,
        words: Annotated[
            str,
            Field(min_length=1, max_length=600, description="What to say. No link."),
        ],
        signature: Name | None = None,
    ) -> PostcardCreated:
        """Write a postcard with a dish. It is not sent: the person sends the link themself."""
        body = {"slug": slug, "to": to, "words": words}
        return await api.post(
            PostcardCreated,
            "/me/postcards",
            body | ({"signature": signature} if signature else {}),
        )

    @server.tool(annotations=READS)
    async def list_postcards() -> Postcards:
        """List the postcards of the person, and which ones were opened."""
        return await api.get(Postcards, "/me/postcards")
