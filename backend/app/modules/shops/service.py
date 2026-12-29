"""Keep the shops of a person, and the prices that were seen there."""

from collections.abc import Sequence
from datetime import datetime, timedelta
from uuid import UUID

from sqlalchemy import and_, func, literal, or_, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.core.errors import ApiError
from app.modules.accounts.models import User
from app.modules.catalog.models import Country
from app.modules.household.pantry import key_of
from app.modules.shops.models import FoundBy, Shop, ShopPrice
from app.modules.shops.schemas import NewPrice, NewShop, PricesNoted

MOST_SHOPS = 10
MOST_PRICES = 1000
# After two months a price is still an idea, and the page says its age.
OLD_AFTER = timedelta(days=60)
# What the person read or paid. Nothing found online replaces it while it is fresh.
SURE = (FoundBy.PERSON, FoundBy.RECEIPT)


def list_shops(db: Session, user_id: UUID) -> Sequence[Shop]:
    """Return the shops, the first one added first."""
    return db.scalars(select(Shop).where(Shop.user_id == user_id).order_by(Shop.id)).all()


def find_shop(db: Session, user_id: UUID, shop_id: UUID, *, lock: bool = False) -> Shop:
    """Return a shop of this person. That of someone else does not exist."""
    shop = db.get(Shop, shop_id, with_for_update=lock)
    if shop is None or shop.user_id != user_id:
        raise ApiError(404, "not_found", "This shop is not here.")
    return shop


def add_shop(db: Session, user_id: UUID, wanted: NewShop) -> Shop:
    """Add a shop. The same one twice stays one."""
    if db.get(Country, wanted.country) is None:
        raise ApiError(422, "invalid_request", "This country is not known.", fields=["country"])
    # Locked, so that two requests together cannot pass the limit.
    db.get_one(User, user_id, with_for_update={"of": User})
    shops = list_shops(db, user_id)
    for shop in shops:
        same = (shop.name.lower(), shop.place.lower(), shop.country, shop.currency)
        if same == (wanted.name.lower(), wanted.place.lower(), wanted.country, wanted.currency):
            return shop
    if len(shops) >= MOST_SHOPS:
        raise ApiError(409, "too_many_shops", "Take a shop out first.")
    shop = Shop(user_id=user_id, **wanted.model_dump())
    db.add(shop)
    db.flush()
    return shop


def note_prices(
    db: Session,
    shop: Shop,
    prices: Sequence[NewPrice],
    found_by: FoundBy,
    found_on: datetime | None = None,
) -> PricesNoted:
    """Write prices. What the person read themselves stays until it is old."""
    if found_by not in SURE and any(price.source is None for price in prices):
        raise ApiError(
            422, "source_needed", "Give the page that shows each price.", fields=["source"]
        )
    db.refresh(shop, with_for_update=True)
    # The last one wins when a food comes twice: one statement cannot write a row twice.
    by_key = {key_of(price.food): price for price in prices}
    known = set(db.scalars(select(ShopPrice.key).where(ShopPrice.shop_id == shop.id)))
    if len(known | set(by_key)) > MOST_PRICES:
        raise ApiError(409, "too_many_prices", "This shop has too many prices.")
    answer = PricesNoted(noted=[], kept=[])
    for key, price in by_key.items():
        values = price.model_dump() | {"found_by": found_by, "found_on": found_on or func.now()}
        written = db.scalar(
            insert(ShopPrice)
            .values(shop_id=shop.id, key=key, **values)
            .on_conflict_do_update(
                index_elements=["shop_id", "key"],
                set_=values,
                where=and_(
                    # An old receipt does not hide what is known since.
                    ShopPrice.found_on <= (found_on or func.now()),
                    or_(
                        ShopPrice.found_by.not_in(SURE),
                        ShopPrice.found_on < func.now() - OLD_AFTER,
                        literal(found_by in SURE),
                    ),
                ),
            )
            .returning(ShopPrice.id)
        )
        (answer.noted if written else answer.kept).append(price.food)
    return answer


def forget_price(db: Session, shop: Shop, price_id: UUID) -> None:
    """Delete a price that is wrong."""
    price = db.get(ShopPrice, price_id)
    if price is None or price.shop_id != shop.id:
        raise ApiError(404, "not_found", "This price is not here.")
    db.delete(price)
