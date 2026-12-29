"""Where the person shops, and what the basket costs there. Every price is approximate."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request

from app.api.v1.dependencies import AppSettings, CurrentUser, Db
from app.api.v1.model_access import may_use_model
from app.api.v1.token_access import HouseholdReader, HouseholdWriter
from app.modules.planning.basket import Basket
from app.modules.planning.schemas import Servings
from app.modules.shops import service
from app.modules.shops.estimate import estimate_basket
from app.modules.shops.models import FoundBy, Shop
from app.modules.shops.plate import PlateCost, cost_plate
from app.modules.shops.schemas import (
    Estimate,
    NewPrices,
    NewShop,
    PricesNoted,
    ShopItem,
    Shops,
)

router = APIRouter(prefix="/me/shops", tags=["shops"])


def _find_own(shop_id: UUID, user: CurrentUser, db: Db) -> Shop:
    return service.find_shop(db, user.id, shop_id)


OwnShop = Annotated[Shop, Depends(_find_own)]


@router.get("", operation_id="listShops")
def list_shops(user: HouseholdReader, db: Db, settings: AppSettings) -> Shops:
    """Return the shops of the person."""
    items = [ShopItem.model_validate(shop) for shop in service.list_shops(db, user.id)]
    return Shops(items=items, can_search=may_use_model(settings, user))


@router.post("", operation_id="addShop", status_code=201)
def add_shop(body: NewShop, user: HouseholdWriter, db: Db) -> ShopItem:
    """Add a shop. The same one twice stays one."""
    return ShopItem.model_validate(service.add_shop(db, user.id, body))


@router.delete("/{shop_id}", operation_id="removeShop", status_code=204)
def remove_shop(shop: OwnShop, db: Db) -> None:
    """Forget a shop and its prices."""
    db.delete(shop)


@router.post("/{shop_id}/estimate", operation_id="estimateBasket")
def estimate(shop_id: UUID, body: Basket, user: HouseholdReader, db: Db) -> Estimate:
    """Say what a basket costs in this shop, roughly. Nothing is stored."""
    return estimate_basket(db, service.find_shop(db, user.id, shop_id), body, user.id)


@router.get("/{shop_id}/plates/{slug}", operation_id="costPlate")
def read_plate(
    shop_id: UUID,
    slug: str,
    user: HouseholdReader,
    db: Db,
    servings: Annotated[Servings | None, Query()] = None,
) -> PlateCost:
    """Say what a dish and one plate of it cost, with the prices of this shop."""
    return cost_plate(db, service.find_shop(db, user.id, shop_id), slug, servings, user.id)


@router.post("/{shop_id}/prices", operation_id="notePrices")
def note_prices(
    shop_id: UUID, body: NewPrices, request: Request, user: HouseholdWriter, db: Db
) -> PricesNoted:
    """Write prices that were read in the shop or online. A program must give the page."""
    # Only a program sends this header: a browser has a session.
    is_program = "authorization" in request.headers
    found_by = FoundBy.PROGRAM if is_program else FoundBy.PERSON
    return service.note_prices(db, service.find_shop(db, user.id, shop_id), body.prices, found_by)


@router.delete("/{shop_id}/prices/{price_id}", operation_id="forgetPrice", status_code=204)
def forget_price(shop: OwnShop, price_id: UUID, db: Db) -> None:
    """Delete a price that is wrong."""
    service.forget_price(db, shop, price_id)
