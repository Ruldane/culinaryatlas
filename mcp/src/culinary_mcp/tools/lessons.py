"""Tools that teach: the gestures, and what a child can do."""

from typing import Annotated, Literal

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from pydantic import Field

from culinary_mcp.answers.lessons import Gesture, GestureList, GestureNames, LittleChefs
from culinary_mcp.api_client import CulinaryApi
from culinary_mcp.tools.annotations import READS
from culinary_mcp.tools.recipes import Slug

Language = Literal["en", "fr"]


def add_lessons(server: MCPServer, api: CulinaryApi) -> None:
    """Register the tools."""

    @server.tool(annotations=READS)
    async def list_gestures(language: Language = "en") -> GestureNames:
        """List the gestures of the kitchen that the site explains: chop, poach, fold in..."""
        found = await api.get(GestureList, "/gestures", {"language": language})
        return GestureNames.model_validate(found.model_dump())

    @server.tool(annotations=READS)
    async def explain_gesture(
        gesture: Annotated[str, Field(max_length=60, description="Its id, or a word of a recipe.")],
        language: Language = "en",
    ) -> Gesture:
        """Explain one gesture: three movements and the mistake to avoid."""
        wanted = gesture.strip().lower()
        for one in (await api.get(GestureList, "/gestures", {"language": language})).items:
            if wanted in {one.id, one.name.lower(), *one.words}:
                return one
        raise ToolError("The site does not explain this gesture. See list_gestures.")

    @server.tool(annotations=READS)
    async def share_with_child(slug: Slug) -> LittleChefs:
        """Say for each step of a recipe what a child can do by age, and what stays with the adult.

        Never make a step easier than this answer says. An adult is always in the room.
        """
        return await api.get(LittleChefs, f"/recipes/{slug}/little-chefs")
