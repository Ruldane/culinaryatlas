"""Tools of the restaurants of one evening."""

from typing import Annotated, Literal

from mcp.server import MCPServer
from pydantic import AwareDatetime, BaseModel, Field

from culinary_mcp.answers.restaurants import RestaurantOpened, Restaurants
from culinary_mcp.api_client import CulinaryApi
from culinary_mcp.tools.annotations import ADDS, READS
from culinary_mcp.tools.recipes import Slug


class Dish(BaseModel):
    """A line of the menu."""

    slug: Slug
    price: Annotated[int, Field(ge=0, le=99, description="In play money. It is a game.")]


def add_restaurants(server: MCPServer, api: CulinaryApi) -> None:
    """Register the tools."""

    @server.tool(annotations=ADDS)
    async def open_restaurant(
        name: Annotated[str, Field(min_length=1, max_length=40)],
        opens_at: Annotated[AwareDatetime, Field(description="The evening, with the time zone.")],
        seats: Annotated[int, Field(ge=1, le=30)],
        dishes: Annotated[list[Dish], Field(min_length=1, max_length=8)],
        coin: Literal["smiles", "songs", "hugs", "stories"] = "smiles",
    ) -> RestaurantOpened:
        """Open a restaurant at the person's home for one evening, with a menu.

        Nobody is invited by this tool: the person sends the link themself.
        """
        body = {
            "name": name,
            "opens_at": opens_at.isoformat(),
            "seats": seats,
            "coin": coin,
            "dishes": [dish.model_dump() for dish in dishes],
        }
        return await api.post(RestaurantOpened, "/me/restaurants", body)

    @server.tool(annotations=READS)
    async def list_restaurants() -> Restaurants:
        """List the restaurants of the person, their menus and the seats that are left."""
        return await api.get(Restaurants, "/me/restaurants")
