"""F19: add up what several recipes ask for, without ever mixing what cannot be added."""

from decimal import Decimal

import pytest

from app.modules.planning.amounts import Amount, add_up, take_away


def _amount(text: str) -> Amount:
    quantity, _, unit = text.partition(" ")
    return Amount(Decimal(quantity), unit or None)


@pytest.mark.parametrize(
    ("parts", "total"),
    [
        (["200 g", "300 g"], "500 g"),
        (["800 g", "0.7 kg"], "1.5 kg"),
        (["2 tbsp", "1 tbsp"], "3 tbsp"),
        (["2 tbsp", "1 tsp"], "35 ml"),
        (["1 cup", "0.5 l"], "740 ml"),
        (["1 lb", "100 g"], "554 g"),
        (["1.5", "1"], "3"),
        (["0.5 can", "0.25 can"], "1 can"),
    ],
)
def test_what_has_the_same_nature_is_added(parts: list[str], total: str) -> None:
    assert add_up([_amount(part) for part in parts]) == [_amount(total)]


def test_what_cannot_be_compared_stays_apart() -> None:
    parts = [_amount(part) for part in ("100 g", "2 tbsp", "3", "1 can", "50 g")]

    assert add_up(parts) == [_amount(part) for part in ("150 g", "2 tbsp", "3", "1 can")]


@pytest.mark.parametrize(
    ("needed", "at_home", "left"),
    [
        ("500 g", ["200 g"], "300 g"),
        ("1 kg", ["200 g", "0.3 kg"], "500 g"),
        ("500 g", ["1 kg"], None),
        ("3", ["2"], "1"),
        ("500 g", ["2"], "500 g"),
    ],
)
def test_what_is_at_home_is_taken_away(needed: str, at_home: list[str], left: str | None) -> None:
    result = take_away(_amount(needed), [_amount(item) for item in at_home])

    assert result == (_amount(left) if left else None)
