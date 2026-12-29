"""From the price of a packet to what a dish costs. Only rules: no model counts here."""

from collections.abc import Sequence
from dataclasses import dataclass
from decimal import ROUND_CEILING, ROUND_HALF_UP, Decimal

from app.modules.planning.amounts import Amount

_CENT = Decimal("0.01")
# A can or a bunch is one thing on the shelf.
_ONE_THING = {"", "can", "bunch"}


@dataclass(frozen=True)
class Pack:
    """What a price pays for."""

    price: Decimal
    amount: Amount
    # Sold by weight: the client takes what they need.
    loose: bool


@dataclass(frozen=True)
class Bought:
    """What one food costs."""

    # Nothing for what is weighed.
    packs: int | None
    cost: Decimal
    # The part that goes in the dishes. The rest stays in the cupboard.
    used: Decimal
    # The amounts could not be compared well.
    rough: bool


def _share(need: Amount, pack: Amount) -> tuple[Decimal, bool] | None:
    """Say how many packets a need fills, and whether that is rough."""
    share = need.size / pack.size
    natures = {need.nature, pack.nature}
    if len(natures) == 1:
        return share, False
    # A milliliter of food weighs about a gram: enough to choose a packet.
    if natures == {"g", "ml"} or natures <= _ONE_THING:
        return share, True
    return None


def buy(needs: Sequence[Amount], pack: Pack) -> Bought:
    """Return what to pay for one food. What cannot be compared counts as one packet."""
    shares = [_share(need, pack.amount) for need in needs]
    known = [share for share in shares if share]
    total = sum((share for share, _ in known), Decimal(0)) or Decimal(1)
    rough = not known or None in shares or any(is_rough for _, is_rough in known)
    used = (pack.price * total).quantize(_CENT, ROUND_HALF_UP)
    if pack.loose:
        return Bought(None, used, used, rough)
    packs = int(total.to_integral_value(ROUND_CEILING))
    return Bought(packs, pack.price * packs, used, rough)
