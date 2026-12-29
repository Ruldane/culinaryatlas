"""Look on the web for the prices that a basket misses. Only what a page showed is kept."""

from collections.abc import Sequence
from dataclasses import replace
from typing import Any
from uuid import UUID

from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.kitchen.models import HelpKind, KitchenRequest
from app.ai.orchestration.meter import Meter
from app.ai.orchestration.models import RunStatus
from app.ai.providers.base import ModelError, Task, Web
from app.ai.schemas.outputs import FoundPrice, FoundPrices
from app.core.errors import ApiError
from app.infrastructure.orm import SessionFactory
from app.modules.household.pantry import key_of
from app.modules.shops.models import FoundBy, Shop
from app.modules.shops.schemas import NewPrice, UnpricedFood
from app.modules.shops.service import note_prices

FIND_PRICES = Task("find_prices", FoundPrices, max_tokens=16_000, effort="low")
# Each food costs about six cents, with what the search makes the model read.
# The person can ask again for the rest.
MOST_FOODS = 8
MOST_SEARCHES = 6


def find_waiting(db: Session, user_id: UUID, shop: Shop) -> KitchenRequest | None:
    """Return the search that already runs for this shop. The caller holds its lock."""
    return db.scalar(
        select(KitchenRequest).where(
            KitchenRequest.user_id == user_id,
            KitchenRequest.kind == HelpKind.PRICES,
            KitchenRequest.status.in_([RunStatus.QUEUED, RunStatus.RUNNING]),
            KitchenRequest.question["shop_id"].astext == str(shop.id),
        )
    )


def write_question(shop: Shop, foods: Sequence[UnpricedFood]) -> dict[str, Any]:
    """Keep what to look for. Nothing in it says who asks."""
    if not foods:
        raise ApiError(409, "prices_known", "Every food of this basket has a price.")
    return {
        "shop_id": str(shop.id),
        "search": {
            "shop": shop.name,
            "place": shop.place,
            "country": shop.country,
            "currency": shop.currency,
            "foods": [{"food": food.name, "needed": food.needed} for food in foods],
        },
    }


def find_prices(factory: SessionFactory, meter: Meter, question: dict[str, Any]) -> dict[str, Any]:
    """Search, check each price, and write those that remain."""
    shop_id, wanted = UUID(question["shop_id"]), question["search"]
    with factory() as db:
        if db.get(Shop, shop_id) is None:
            raise ModelError("shop_gone")
    foods = [food["food"] for food in wanted["foods"]]
    web = Web(wanted["country"], min(len(foods) + 1, MOST_SEARCHES))
    reply = meter.search(replace(FIND_PRICES, web=web), wanted)
    checked = [
        price
        for one in reply.output.prices
        if (price := _check(one, foods, wanted["currency"], reply.sources))
    ]
    if checked:
        with factory.begin() as db:
            shop = db.get(Shop, shop_id)
            if shop is None:
                raise ModelError("shop_gone")
            note_prices(db, shop, checked, FoundBy.ASSISTANT)
    found = {price.food for price in checked}
    return {
        "found": [food for food in foods if food in found],
        "not_found": [food for food in foods if food not in found],
    }


def _check(
    one: FoundPrice, foods: Sequence[str], currency: str, sources: frozenset[str]
) -> NewPrice | None:
    """Return the price, or nothing when no page of the search can prove it."""
    names = {key_of(food): food for food in foods}
    food = names.get(key_of(one.food))
    if food is None or one.currency.upper() != currency or one.source not in sources:
        return None
    try:
        return NewPrice.model_validate(
            {
                "food": food,
                "price": f"{one.price:.2f}",
                "quantity": str(one.quantity),
                "unit": one.unit,
                "loose": one.loose,
                "product": one.product,
                "basis": one.basis,
                "source": one.source,
            }
        )
    except ValidationError:
        return None
