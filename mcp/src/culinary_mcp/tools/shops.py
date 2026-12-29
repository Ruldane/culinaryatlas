"""Tools of the shops. This server opens no page: the program searches with its own tools."""

from typing import Annotated, Literal
from uuid import UUID

from mcp.server import MCPServer
from pydantic import BaseModel, Field

from culinary_mcp.answers.shops import Estimate, PriceSearch, PricesNoted, Shop, Shops
from culinary_mcp.api_client import CulinaryApi
from culinary_mcp.tools.annotations import ADDS, ASKS, READS
from culinary_mcp.tools.housekeeping import Unit
from culinary_mcp.tools.ideas import Dishes

UsePantry = Annotated[bool, Field(description="Take away what is at home.")]


class SeenOnline(BaseModel):
    """A price that a page showed. Never a guess, and never a converted currency."""

    food: Annotated[
        str, Field(min_length=1, max_length=200, description="The name that estimate_basket gives.")
    ]
    price: Annotated[float, Field(gt=0, description="The full price, in the shop's currency.")]
    quantity: Annotated[
        float, Field(gt=0, description="What it pays for: 1 with kg, 12 without a unit for eggs.")
    ]
    unit: Unit | None = None
    source: Annotated[
        str, Field(pattern="^https://", max_length=1000, description="The page that shows it.")
    ]
    loose: Annotated[bool, Field(description="Weighed for each client, as fruit often is.")] = False
    product: Annotated[str, Field(max_length=160, description="What the page calls it.")] = ""
    basis: Annotated[
        Literal["shop", "other"], Field(description="other: seen in another shop of the country.")
    ] = "shop"


def add_shops(server: MCPServer, api: CulinaryApi) -> None:
    """Register the tools."""

    @server.tool(annotations=READS)
    async def list_shops() -> Shops:
        """List the shops where the person goes."""
        return await api.get(Shops, "/me/shops")

    @server.tool(annotations=ADDS)
    async def add_shop(
        name: Annotated[str, Field(min_length=1, max_length=80)],
        country: Annotated[str, Field(pattern="^[A-Z]{2}$", description="Two letters.")],
        currency: Annotated[str, Field(pattern="^[A-Z]{3}$", description="Three letters.")],
        place: Annotated[str, Field(max_length=80, description="A town, if they say it.")] = "",
    ) -> Shop:
        """Add a shop that the person names. The same one twice stays one."""
        body = {"name": name, "place": place, "country": country, "currency": currency}
        return await api.post(Shop, "/me/shops", body)

    @server.tool(annotations=READS)
    async def estimate_basket(
        shop_id: UUID, recipes: Dishes, use_pantry: UsePantry = True
    ) -> Estimate:
        """Say what some recipes cost in a shop, roughly, and which foods have no price yet.

        For those in missing, or old, search the web for this shop and its country, then
        write what you read with note_shop_prices and ask for the estimate again.
        """
        body = {"recipes": [one.model_dump() for one in recipes], "use_pantry": use_pantry}
        return await api.post(Estimate, f"/me/shops/{shop_id}/estimate", body)

    @server.tool(annotations=ADDS)
    async def note_shop_prices(
        shop_id: UUID, prices: Annotated[list[SeenOnline], Field(min_length=1, max_length=60)]
    ) -> PricesNoted:
        """Write prices that you read on web pages. Leave out a food whose price you did not see."""
        body = {"prices": [price.model_dump() for price in prices]}
        return await api.post(PricesNoted, f"/me/shops/{shop_id}/prices", body)

    @server.tool(annotations=ASKS)
    async def search_shop_prices(
        shop_id: UUID, recipes: Dishes, use_pantry: UsePantry = True
    ) -> PriceSearch:
        """Let the model of the site search the web for up to 8 missing prices. It costs money.

        Use it only when you cannot search the web yourself. Read it with get_price_search.
        """
        basket = {"recipes": [one.model_dump() for one in recipes], "use_pantry": use_pantry}
        body = {"shop_id": str(shop_id), "basket": basket}
        return await api.post(PriceSearch, "/assistant/price-searches", body)

    @server.tool(annotations=READS)
    async def get_price_search(search_id: UUID) -> PriceSearch:
        """Read a search. Ask again after a few seconds until its status is final."""
        return await api.get(PriceSearch, f"/assistant/price-searches/{search_id}")
