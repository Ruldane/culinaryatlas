"""Read quantities as people write them: "1 1/2", "½", "1,5", "2-3"."""

import re
from decimal import Decimal
from fractions import Fraction
from typing import get_args

from app.modules.catalog.content import Unit

_VULGAR = {
    "¼": "1/4", "½": "1/2", "¾": "3/4", "⅓": "1/3", "⅔": "2/3",
    "⅕": "1/5", "⅛": "1/8", "⅜": "3/8", "⅝": "5/8", "⅞": "7/8",
}  # fmt: skip
_NUMBER = r"\d+(?:[.,]\d+)?(?:\s*/\s*\d+)?(?:\s+\d+\s*/\s*\d+)?"
_AMOUNT = re.compile(rf"\s*({_NUMBER})(?:\s*(?:-|\u2013|\u2014|to)\s*({_NUMBER}))?\s*")
_UNIT_NAMES = {
    "g": "gram grams gramme grammes gm gms gr",
    "kg": "kilogram kilograms kilo kilos kgs",
    "ml": "milliliter milliliters millilitre millilitres mls cc",
    "l": "liter liters litre litres",
    "tsp": "teaspoon teaspoons tsps",
    "tbsp": "tablespoon tablespoons tbsps tbs",
    "cup": "cups",
    "oz": "ounce ounces ozs",
    "lb": "pound pounds lbs",
    "clove": "cloves",
    "slice": "slices",
    "sprig": "sprigs",
    "bunch": "bunches",
    "can": "cans tin tins",
}
_UNITS: dict[str, str] = {unit: unit for unit in get_args(Unit)} | {
    name: unit for unit, names in _UNIT_NAMES.items() for name in names.split()
}


def _spell(text: str) -> str:
    """Write the one-character fractions with digits."""
    for sign, digits in _VULGAR.items():
        text = text.replace(sign, f" {digits}")
    return text.replace("\N{FRACTION SLASH}", "/").strip()


def _to_decimal(text: str) -> Decimal:
    total = sum(Fraction(part) for part in re.sub(r"\s*/\s*", "/", text.replace(",", ".")).split())
    return round(Decimal(total.numerator) / Decimal(total.denominator), 3)


def split_quantity(text: str) -> tuple[Decimal | None, Decimal | None, str]:
    """Take the quantity at the start of a line. Return it, its upper bound and the rest."""
    spelled = _spell(text)
    match = _AMOUNT.match(spelled)
    try:
        if match:
            low = _to_decimal(match[1])
            high = _to_decimal(match[2]) if match[2] else None
            if low > 0 and (high is None or high > low):
                return low, high, spelled[match.end() :]
    except (ZeroDivisionError, ValueError):
        pass
    return None, None, text.strip()


def read_quantity(text: str) -> tuple[Decimal | None, Decimal | None]:
    """Read a whole field. Raise when it holds anything else than a quantity."""
    if not text.strip():
        return None, None
    low, high, rest = split_quantity(text)
    if low is None or rest:
        raise ValueError("this is not a quantity")
    return low, high


def write_quantity(low: Decimal | None, high: Decimal | None) -> str:
    """Write a quantity so that `read_quantity` gives it back."""
    return " - ".join(f"{value.normalize():f}" for value in (low, high) if value is not None)


def read_unit(word: str) -> str | None:
    """Return the unit that a word means, or nothing."""
    # "T" is a tablespoon and "t" a teaspoon in many American recipes.
    if word in ("T", "T."):
        return "tbsp"
    if word in ("t", "t."):
        return "tsp"
    return _UNITS.get(word.lower().rstrip("."))
