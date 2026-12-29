"""Put a confirmed receipt away: the food in the pantry, the prices with their shop."""

from datetime import UTC, date, datetime, time, timedelta
from decimal import Decimal
from typing import Annotated
from uuid import UUID

from pydantic import AfterValidator, BaseModel, ConfigDict, Field
from sqlalchemy.orm import Session

from app.core.errors import ApiError
from app.modules.household.pantry import add_items
from app.modules.household.schemas import FoodName, Measured, NewPantryItem
from app.modules.shops.models import FoundBy
from app.modules.shops.schemas import Money, NewPrice, Product
from app.modules.shops.service import find_shop, note_prices

CENT = Decimal("0.01")
# Someone who finds an old receipt in a pocket. Older than that, a price says nothing.
OLDEST = timedelta(days=400)


def _check_day(day: date | None) -> date | None:
    today = datetime.now(UTC).date()
    # One day more, for those who live ahead of UTC.
    if day and not today - OLDEST <= day <= today + timedelta(days=1):
        raise ValueError("a day of the last year")
    return day


class ReceiptLine(Measured):
    """One line, as the person confirmed it. Its amount is that of one pack."""

    model_config = ConfigDict(extra="forbid")

    name: FoodName = Field(description="Plain, as a recipe would say it.")
    product: Product = Field("", description="The words of the receipt.")
    packs: Annotated[int, Field(ge=1, le=100)] = 1
    price: Money | None = Field(None, description="Paid for the whole line.")
    loose: bool = Field(False, description="Weighed at the shop.")
    frozen: bool = Field(False, description="It goes in the freezer.")


class Receipt(BaseModel):
    """What was bought, and where. Without a shop, the prices are not kept."""

    model_config = ConfigDict(extra="forbid")

    shop_id: UUID | None = None
    day: Annotated[date | None, AfterValidator(_check_day)] = None
    lines: Annotated[list[ReceiptLine], Field(min_length=1, max_length=60)]


class PutAway(BaseModel):
    """What entered the pantry, and whose price is now known."""

    added: list[str]
    priced: list[str]


def put_receipt_away(db: Session, user_id: UUID, receipt: Receipt) -> PutAway:
    """Fill the pantry and note the prices, both or nothing."""
    add_items(db, user_id, [_to_item(line) for line in receipt.lines])
    answer = PutAway(added=[line.name for line in receipt.lines], priced=[])
    prices = [_to_price(line) for line in receipt.lines if line.price]
    if receipt.shop_id is None:
        return answer
    shop = find_shop(db, user_id, receipt.shop_id)
    if prices:
        seen_at = _hour_of(receipt.day)
        answer.priced = note_prices(db, shop, prices, FoundBy.RECEIPT, seen_at).noted
    return answer


def _to_item(line: ReceiptLine) -> NewPantryItem:
    quantity = line.quantity * line.packs if line.quantity else None
    # Two packets of an unknown size are still two.
    if quantity is None and line.packs > 1:
        quantity = Decimal(line.packs)
    if quantity and quantity > 100_000:
        raise ApiError(422, "invalid_request", "This is too much.", fields=["quantity"])
    return NewPantryItem(name=line.name, quantity=quantity, unit=line.unit, frozen=line.frozen)


def _to_price(line: ReceiptLine) -> NewPrice:
    each = max((line.price or CENT) / line.packs, CENT).quantize(CENT)
    return NewPrice(
        food=line.name,
        product=line.product,
        price=each,
        quantity=line.quantity or Decimal(1),
        unit=line.unit,
        loose=line.loose,
    )


def _hour_of(day: date | None) -> datetime:
    """Return the end of that day, never in the future."""
    now = datetime.now(UTC)
    return min(now, datetime.combine(day, time.max, UTC)) if day else now
