"""Add quantities. Only what has the same nature is added: a spoon of flour is not a weight."""

from collections.abc import Iterable
from dataclasses import dataclass
from decimal import ROUND_CEILING, ROUND_HALF_UP, Decimal

# What one unit is worth in grams or in milliliters. A cup is the one of American recipes.
MASS = {"g": Decimal(1), "kg": Decimal(1000), "oz": Decimal("28.35"), "lb": Decimal("453.592")}
VOLUME = {
    "ml": Decimal(1),
    "l": Decimal(1000),
    "tsp": Decimal(5),
    "tbsp": Decimal(15),
    "cup": Decimal(240),
}
_METRIC = {"g": "kg", "ml": "l"}


@dataclass(frozen=True)
class Amount:
    """A quantity. Without a unit, things are counted."""

    quantity: Decimal
    unit: str | None

    @property
    def nature(self) -> str:
        """Two amounts can be added when they have the same nature."""
        if self.unit in MASS:
            return "g"
        if self.unit in VOLUME:
            return "ml"
        return self.unit or ""

    @property
    def size(self) -> Decimal:
        """The quantity in the smallest unit of its nature."""
        worth = MASS | VOLUME
        return self.quantity * worth.get(self.unit or "", Decimal(1))


def _write(size: Decimal, nature: str) -> Amount:
    """Write a size as a person would buy it."""
    if nature not in _METRIC:
        # Nobody buys half an egg.
        return Amount(size.to_integral_value(ROUND_CEILING), nature or None)
    rounded = size.quantize(Decimal(1) if size >= 10 else Decimal("0.1"), ROUND_HALF_UP)
    if rounded >= 1000:
        return Amount((rounded / 1000).normalize(), _METRIC[nature])
    return Amount(rounded.normalize(), nature)


def _join(amounts: list[Amount]) -> Amount:
    """Add amounts of one nature. A unit that they all share is kept."""
    [*units] = {amount.unit for amount in amounts}
    if len(units) == 1 and units[0] in MASS | VOLUME:
        total = sum((amount.quantity for amount in amounts), Decimal(0))
        return Amount(total.quantize(Decimal("0.01"), ROUND_HALF_UP).normalize(), units[0])
    return _write(sum((amount.size for amount in amounts), Decimal(0)), amounts[0].nature)


def add_up(amounts: Iterable[Amount]) -> list[Amount]:
    """Return one total for each nature, in the order they came."""
    groups: dict[str, list[Amount]] = {}
    for amount in amounts:
        groups.setdefault(amount.nature, []).append(amount)
    return [_join(group) for group in groups.values()]


def take_away(needed: Amount, at_home: Iterable[Amount]) -> Amount | None:
    """Return what is still missing, or nothing. What cannot be compared changes nothing."""
    alike = [amount for amount in at_home if amount.nature == needed.nature]
    if not alike:
        return needed
    left = needed.size - sum((amount.size for amount in alike), Decimal(0))
    return _write(left, needed.nature) if left > 0 else None
