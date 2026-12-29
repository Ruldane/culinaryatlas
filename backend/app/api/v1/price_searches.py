"""The model of the site looks for prices on the web. The answer comes later: ask again for it."""

from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Response
from pydantic import BaseModel, ConfigDict

from app.ai.kitchen.models import HelpKind, KitchenRequest
from app.ai.kitchen.service import find_request, start_request
from app.ai.kitchen.shopping import MOST_FOODS, find_waiting, write_question
from app.api.v1.dependencies import AppSettings, Db, Limiter
from app.api.v1.model_access import may_use_model
from app.api.v1.token_access import AssistantUser
from app.core.errors import ApiError
from app.modules.planning.basket import Basket
from app.modules.shops.estimate import estimate_basket, foods_to_price
from app.modules.shops.service import find_shop

router = APIRouter(prefix="/assistant/price-searches", tags=["assistant"])


class NewSearch(BaseModel):
    """A basket, and the shop where it is bought."""

    model_config = ConfigDict(extra="forbid")

    shop_id: UUID
    basket: Basket


class PriceSearch(BaseModel):
    """A search. Ask again until `status` is final. The prices are then in the estimate."""

    id: UUID
    shop_id: UUID
    status: Literal["queued", "running", "succeeded", "failed"]
    error: str | None
    asked: list[str]
    found: list[str]
    not_found: list[str]


def _describe(request: KitchenRequest) -> PriceSearch:
    question = request.question
    return PriceSearch.model_validate(
        {
            "id": request.id,
            "shop_id": question["shop_id"],
            "status": request.status,
            "error": request.error,
            "asked": [food["food"] for food in question["search"]["foods"]],
            "found": request.result.get("found", []),
            "not_found": request.result.get("not_found", []),
        }
    )


@router.post("", operation_id="searchPrices", status_code=202)
def search_prices(
    body: NewSearch, user: AssistantUser, db: Db, settings: AppSettings, limiter: Limiter
) -> PriceSearch:
    """Look for the prices that this basket misses, a few at a time. Each search is paid."""
    if not may_use_model(settings, user):
        raise ApiError(409, "model_off", "No model answers for this account.")
    # Locked: two clicks together start one search.
    shop = find_shop(db, user.id, body.shop_id, lock=True)
    waiting = find_waiting(db, user.id, shop)
    if waiting:
        return _describe(waiting)
    foods = foods_to_price(estimate_basket(db, shop, body.basket, user.id), MOST_FOODS)
    question = write_question(shop, foods)
    limiter.hit("search_prices", str(user.id), limit=10, seconds=3600)
    return _describe(start_request(db, user.id, HelpKind.PRICES, question))


@router.get("/{search_id}", operation_id="getPriceSearch")
def get_price_search(
    search_id: UUID, user: AssistantUser, db: Db, response: Response
) -> PriceSearch:
    """Return a search and what it found."""
    response.headers["Cache-Control"] = "no-store"
    request = find_request(db, user.id, search_id)
    if request.kind != HelpKind.PRICES:
        raise ApiError(404, "not_found", "This search is not here.")
    return _describe(request)
