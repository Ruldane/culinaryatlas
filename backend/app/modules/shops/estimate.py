"""Say what a basket costs in a shop, and what is not known."""

from collections.abc import Iterable
from datetime import UTC, datetime
from decimal import Decimal
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.household.pantry import key_of
from app.modules.planning.amounts import Amount
from app.modules.planning.basket import Basket, BasketLine, fill_basket, write_amount
from app.modules.shops.models import Shop, ShopPrice
from app.modules.shops.pricing import Pack, buy
from app.modules.shops.schemas import Estimate, FoodPrice, PricedFood, ShopItem, UnpricedFood
from app.modules.shops.service import OLD_AFTER


def estimate_basket(db: Session, shop: Shop, basket: Basket, user_id: UUID) -> Estimate:
    """Count what is to buy. What is probably at home costs nothing."""
    lines = [line for line in fill_basket(db, basket, user_id).lines if line.at_home is None]
    return estimate_lines(db, shop, lines)


def estimate_lines(db: Session, shop: Shop, lines: Iterable[BasketLine]) -> Estimate:
    """Count one price for each food, even when it takes two lines."""
    needs: dict[str, tuple[str, list[Amount]]] = {}
    for line in lines:
        _, amounts = needs.setdefault(key_of(line.name), (line.name, []))
        if line.quantity is not None:
            amounts.append(Amount(line.quantity, line.unit))
    rows = db.scalars(
        select(ShopPrice).where(ShopPrice.shop_id == shop.id, ShopPrice.key.in_(needs))
    )
    prices = {price.key: price for price in rows}
    foods = [
        _count(name, amounts, prices[key])
        for key, (name, amounts) in needs.items()
        if key in prices
    ]
    return Estimate(
        shop=ShopItem.model_validate(shop),
        total=sum((food.cost for food in foods), Decimal(0)),
        used=sum((food.used for food in foods), Decimal(0)),
        foods=foods,
        missing=[
            UnpricedFood(name=name, needed=_write(amounts))
            for key, (name, amounts) in needs.items()
            if key not in prices
        ],
    )


def _count(name: str, amounts: list[Amount], price: ShopPrice) -> PricedFood:
    pack = Pack(price.price, Amount(price.quantity, price.unit), price.loose)
    bought = buy(amounts, pack)
    seen = FoodPrice.model_validate(
        {field: getattr(price, field) for field in FoodPrice.model_fields if field != "old"}
        | {"old": price.found_on < datetime.now(UTC) - OLD_AFTER}
    )
    return PricedFood(
        name=name,
        needed=_write(amounts),
        packs=bought.packs,
        cost=bought.cost,
        used=bought.used,
        rough=bought.rough,
        price=seen,
    )


def _write(amounts: list[Amount]) -> str:
    return " + ".join(write_amount(amount.quantity, amount.unit) for amount in amounts)


def foods_to_price(estimate: Estimate, most: int) -> list[UnpricedFood]:
    """Return what to look for: first what has no price, then what has an old one."""
    old = [
        UnpricedFood(name=food.name, needed=food.needed)
        for food in estimate.foods
        if food.price.old
    ]
    return (estimate.missing + old)[:most]
