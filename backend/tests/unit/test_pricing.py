"""F47: from the price of a packet to the price of a basket. Always approximate, never invented."""

from decimal import Decimal

import pytest

from app.modules.planning.amounts import Amount
from app.modules.shops.pricing import Pack, buy


def _amount(text: str) -> Amount:
    quantity, _, unit = text.partition(" ")
    return Amount(Decimal(quantity), unit or None)


def _pack(text: str, *, loose: bool = False) -> Pack:
    return Pack(Decimal("2.00"), _amount(text), loose)


@pytest.mark.parametrize(
    ("needs", "pack", "packs", "cost", "used", "rough"),
    [
        # A shop does not open a packet: the rest stays in the cupboard.
        (["300 g"], "1 kg", 1, "2.00", "0.60", False),
        (["1.2 kg"], "500 g", 3, "6.00", "4.80", False),
        (["1 kg"], "1000 g", 1, "2.00", "2.00", False),
        (["7"], "6", 2, "4.00", "2.33", False),
        # The same food in two lines fills one packet.
        (["200 g", "0.1 kg"], "1 kg", 1, "2.00", "0.60", False),
        # A spoon against a weight: close enough to choose a packet, and said to be rough.
        (["2 tbsp"], "300 g", 1, "2.00", "0.20", True),
        (["2 can"], "1", 2, "4.00", "4.00", True),
        # Nothing to compare: one packet.
        (["3 clove"], "250 g", 1, "2.00", "2.00", True),
        ([], "1 kg", 1, "2.00", "2.00", True),
        # What can be compared decides alone.
        (["600 g", "2 sprig"], "500 g", 2, "4.00", "2.40", True),
    ],
)
def test_whole_packets_are_bought(
    needs: list[str], pack: str, packs: int, cost: str, used: str, *, rough: bool
) -> None:
    bought = buy([_amount(need) for need in needs], _pack(pack))

    assert (bought.packs, bought.rough) == (packs, rough)
    assert (str(bought.cost), str(bought.used)) == (cost, used)


def test_what_is_weighed_is_paid_by_weight() -> None:
    bought = buy([_amount("300 g")], _pack("1 kg", loose=True))

    assert (bought.packs, str(bought.cost), str(bought.used)) == (None, "0.60", "0.60")


def test_what_is_weighed_but_was_counted_costs_one_measure() -> None:
    bought = buy([_amount("2")], _pack("1 kg", loose=True))

    assert (bought.packs, str(bought.cost), bought.rough) == (None, "2.00", True)
