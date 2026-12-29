"""Tools of the till receipt and of the price of a plate. The program reads the photo itself."""

from datetime import date
from typing import Annotated
from uuid import UUID

from mcp.server import MCPServer
from pydantic import BaseModel, Field

from culinary_mcp.answers.shops import PlateCost, ReceiptKept
from culinary_mcp.api_client import CulinaryApi
from culinary_mcp.tools.annotations import ADDS, READS
from culinary_mcp.tools.housekeeping import Unit
from culinary_mcp.tools.ideas import Servings
from culinary_mcp.tools.recipes import Slug


class ReceiptLine(BaseModel):
    """One line of food. Leave out what nobody eats, and never copy a card number."""

    name: Annotated[
        str,
        Field(min_length=1, max_length=60, description='Plain and in English: "milk". No brand.'),
    ]
    product: Annotated[str, Field(max_length=160, description="The words of the line.")] = ""
    packs: Annotated[int, Field(ge=1, le=100)] = 1
    quantity: Annotated[
        float | None,
        Field(gt=0, le=100_000, description="What one pack holds, only when the line says it."),
    ] = None
    unit: Unit | None = None
    price: Annotated[float | None, Field(gt=0, description="Paid for the whole line.")] = None
    loose: Annotated[bool, Field(description="Weighed at the shop.")] = False
    frozen: Annotated[bool, Field(description="It goes in the freezer.")] = False


def add_receipts(server: MCPServer, api: CulinaryApi) -> None:
    """Register the tools."""

    @server.tool(annotations=ADDS)
    async def keep_receipt(
        lines: Annotated[list[ReceiptLine], Field(min_length=1, max_length=60)],
        shop_id: Annotated[
            UUID | None, Field(description="Of list_shops. Without it, no price is kept.")
        ] = None,
        day: Annotated[date | None, Field(description="As printed on the receipt.")] = None,
    ) -> ReceiptKept:
        """Put the food of a till receipt in the pantry, and remember what it cost.

        Read the receipt that the person gives you, show them the lines, and call this once
        they agree. The same receipt twice fills the pantry twice.
        """
        body = {
            "shop_id": str(shop_id) if shop_id else None,
            "day": day.isoformat() if day else None,
            "lines": [line.model_dump(mode="json") for line in lines],
        }
        return await api.post(ReceiptKept, "/me/receipts", body)

    @server.tool(annotations=READS)
    async def cost_dish(shop_id: UUID, slug: Slug, servings: Servings | None = None) -> PlateCost:
        """Say what a dish and one plate of it cost, with the prices known for a shop.

        With foods in missing, it costs more than this: say so. Never present it as exact.
        """
        params = {"servings": servings}
        return await api.get(PlateCost, f"/me/shops/{shop_id}/plates/{slug}", params)
