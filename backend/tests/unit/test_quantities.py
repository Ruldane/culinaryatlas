"""Quantities as people write them."""

from decimal import Decimal

import pytest

from app.modules.catalog.quantities import read_quantity, read_unit, split_quantity, write_quantity


@pytest.mark.parametrize(
    ("text", "low", "high"),
    [
        ("", None, None),
        ("2", "2", None),
        ("1.5", "1.5", None),
        ("1,5", "1.5", None),
        ("1/2", "0.5", None),
        ("1 1/2", "1.5", None),
        ("1½", "1.5", None),
        ("½", "0.5", None),
        ("1\N{FRACTION SLASH}3", "0.333", None),
        ("2-3", "2", "3"),
        ("2 \N{EN DASH} 3", "2", "3"),
        ("1/2 to 1", "0.5", "1"),
    ],
)
def test_reads_a_quantity(text: str, low: str | None, high: str | None) -> None:
    expected = (low and Decimal(low), high and Decimal(high))

    assert read_quantity(text) == expected


@pytest.mark.parametrize("text", ["some", "0", "1/0", "3-2", "2 eggs", "-1", "1 to"])
def test_refuses_what_is_not_a_quantity(text: str) -> None:
    with pytest.raises(ValueError, match="quantity"):
        read_quantity(text)


def test_splits_a_line() -> None:
    assert split_quantity("1 1/2 cups flour") == (Decimal("1.5"), None, "cups flour")
    assert split_quantity("Salt") == (None, None, "Salt")
    assert split_quantity("2 to 3 eggs") == (Decimal(2), Decimal(3), "eggs")


@pytest.mark.parametrize("text", ["2", "0.5", "2 - 3", "1000"])
def test_writes_a_quantity_that_it_can_read_again(text: str) -> None:
    assert write_quantity(*read_quantity(text)) == text


def test_reads_units_and_their_american_letters() -> None:
    words = ["Tablespoons", "T", "t", "tsp.", "grams", "Cups", "handful"]

    assert [read_unit(word) for word in words] == ["tbsp", "tbsp", "tsp", "tsp", "g", "cup", None]
