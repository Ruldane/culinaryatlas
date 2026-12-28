"""Tools that find recipes."""

from typing import Annotated, Literal

from mcp.server import MCPServer
from pydantic import Field

from culinary_mcp.api_client import CulinaryApi
from culinary_mcp.schemas import Cuisines, Matches, RecipePage
from culinary_mcp.tools.annotations import READS

Food = Annotated[str, Field(min_length=1, max_length=100)]
Group = Literal[
    "gluten", "crustaceans", "eggs", "fish", "peanuts", "soy", "milk", "nuts", "celery",
    "mustard", "sesame", "sulphites", "lupin", "molluscs", "meat", "pork", "alcohol", "honey",
]  # fmt: skip


def add_discovery(server: MCPServer, api: CulinaryApi) -> None:
    """Register the tools."""

    @server.tool(annotations=READS)
    async def search_recipes(
        query: Annotated[str, Field(max_length=100, description="Words of the dish.")] = "",
        ingredients: Annotated[
            list[str], Field(max_length=5, description="Slugs such as `lemon`. All are required.")
        ] = [],  # noqa: B006 - copied by the SDK, never changed
        country: Annotated[
            str | None, Field(pattern="^[A-Z]{2}$", description="Two letters: MA for Morocco.")
        ] = None,
        cuisine: Annotated[
            str | None, Field(max_length=100, description="A slug from list_cuisines.")
        ] = None,
        max_minutes: Annotated[int | None, Field(gt=0, le=100_000)] = None,
        limit: Annotated[int, Field(ge=1, le=20)] = 10,
        cursor: Annotated[str | None, Field(max_length=300)] = None,
    ) -> RecipePage:
        """Search the public recipes. Without words, the newest come first."""
        params = {
            "query": query or None,
            "ingredient": ingredients,
            "country": country,
            "term": cuisine,
            "max_time": max_minutes,
            "limit": limit,
            "cursor": cursor,
        }
        return await api.get(RecipePage, "/recipes", params)

    @server.tool(annotations=READS)
    async def list_cuisines() -> Cuisines:
        """List the cuisines of the atlas that have recipes."""
        return await api.get(Cuisines, "/cuisines")

    @server.tool(annotations=READS)
    async def match_ingredients(
        have: Annotated[list[Food], Field(min_length=1, max_length=30)],
        without_groups: Annotated[list[Group], Field(description="Allergens and others.")] = [],  # noqa: B006
        without_foods: Annotated[list[Food], Field(max_length=30)] = [],  # noqa: B006
        max_minutes: Annotated[int | None, Field(gt=0, le=100_000)] = None,
        limit: Annotated[int, Field(ge=1, le=20)] = 10,
    ) -> Matches:
        """Rank recipes by what is at hand. What the person saved as left out always applies.

        The groups are read from the names of the ingredients. It is not a guarantee.
        """
        params = {
            "have": have,
            "without_group": without_groups,
            "without": without_foods,
            "max_time": max_minutes,
            "limit": limit,
        }
        return await api.get(Matches, "/matches", params)
