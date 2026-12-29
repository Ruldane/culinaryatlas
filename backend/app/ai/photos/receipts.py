"""Read the photo of a till receipt. The person confirms every line."""

from datetime import date
from decimal import Decimal
from typing import Any

from app.ai.orchestration.meter import Meter
from app.ai.providers.base import Task
from app.ai.safety import has_link
from app.ai.schemas.outputs import BoughtFood, SeenReceipt
from app.modules.catalog.foods import read_foods
from app.modules.media.images import render_copies

SEE_RECEIPT = Task("read_receipt", SeenReceipt, max_tokens=12_000)
CENT = Decimal("0.01")


def read_receipt(meter: Meter, content: bytes) -> dict[str, Any]:
    """Return the lines, and where and when. Only the pixels are sent."""
    copies, _ = render_copies(content)
    seen = meter.ask(SEE_RECEIPT, {}, image=copies["large"])
    receipt = {"shop": _clean(seen.shop), "day": _read_day(seen.day), "currency": seen.currency}
    return {"foods": [_describe(food) for food in seen.foods], "receipt": receipt}


def _describe(food: BoughtFood) -> dict[str, Any]:
    price = Decimal(str(food.price)).quantize(CENT) if food.price else None
    quantity = f"{food.quantity:g}" if food.quantity else None
    return {
        "name": food.name.strip(),
        "product": _clean(food.product),
        "packs": food.packs,
        "quantity": quantity,
        "unit": food.unit if quantity else None,
        "price": str(price) if price else None,
        "loose": food.loose,
        "sure": food.sure and read_foods(food.name).known,
    }


def _clean(text: str) -> str:
    """Drop an address of the internet: the bottom of a receipt often has one."""
    text = " ".join(text.split())
    return "" if has_link(text) else text


def _read_day(text: str | None) -> str | None:
    try:
        day = date.fromisoformat(text or "")
    except ValueError:
        return None
    return day.isoformat() if day <= date.today() else None
