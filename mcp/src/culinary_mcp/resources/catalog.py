"""The catalog as resources, for clients that attach a document instead of calling a tool."""

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ResourceError, ToolError
from pydantic import TypeAdapter, ValidationError

from culinary_mcp.api_client import CulinaryApi
from culinary_mcp.schemas import Cuisines, Recipe
from culinary_mcp.tools.recipes import Slug

_SLUG = TypeAdapter[str](Slug)


def add_catalog(server: MCPServer, api: CulinaryApi) -> None:
    """Register the resources."""

    @server.resource("culinary://recipes/{slug}", mime_type="application/json")
    async def recipe(slug: str) -> str:
        """A public recipe with its origin and credits."""
        try:
            found = await api.get(Recipe, f"/recipes/{_SLUG.validate_python(slug)}")
        except (ToolError, ValidationError) as error:
            text = str(error) if isinstance(error, ToolError) else "This is not a recipe."
            raise ResourceError(text) from None
        return found.model_dump_json()

    @server.resource("culinary://cuisines", mime_type="application/json")
    async def cuisines() -> str:
        """The cuisines of the atlas that have recipes."""
        try:
            return (await api.get(Cuisines, "/cuisines")).model_dump_json()
        except ToolError as error:
            raise ResourceError(str(error)) from None
