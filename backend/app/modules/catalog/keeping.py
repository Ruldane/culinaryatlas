"""Fixed rules on what is cooked today and eaten later. No model.

The delays are the strictest of three official sources: 48 hours in the fridge, and 24 for rice
(Food Standards Agency), 3 days (Anses), 3 to 4 days (USDA). See docs/delivery/CHOICES-4.md.
"""

import re
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from enum import StrEnum
from typing import Self

from app.modules.catalog.foods import FoodGroup, read_foods, words_of
from app.modules.catalog.models import RecipeVersion

FRIDGE_DAYS = 2
SHORT_FRIDGE_DAYS = 1

_FISH = {FoodGroup.FISH, FoodGroup.CRUSTACEANS, FoodGroup.MOLLUSCS}
_NOT_FISH = {"sauce", "stock", "broth", "paste", "powder"}
_NOT_RICE = {"vinegar", "noodle", "flour", "paper", "wine", "vermicelli", "syrup", "wrapper"}
# They turn to water, or to grains.
_FREEZES_BADLY = {"potato", "cream", "yogurt", "yoghurt", "mayonnaise", "lettuce", "cucumber"}

_RAW_DISH = re.compile(
    r"\b(tartare|ceviche|carpaccio|crudo|sashimi|sushi|poke|gravlax|tiramisu|mousse|mayonnaise"
    r"|aioli|eggnog|carbonara|hollandaise|b[ée]arnaise)\b",
    re.IGNORECASE,
)
_RAW = re.compile(
    r"\b(raw (egg|yolk|white|fish|beef|meat|salmon|tuna)|(œuf|oeuf|jaune)s? crus?)", re.I
)
_HEAT = re.compile(
    r"\b(cook|bak|boil|simmer|roast|fry|frie|brais|stew|grill|steam|saut|brown|poach|heat|oven"
    r"|broil|toast|cui[rst]|four\b|mijot|bouill|r[ôo]ti|chauff|po[êe]l|griller)",
    re.IGNORECASE,
)
_CRISP = re.compile(r"\b(deep[- ]?f(ry|ried)|crisp|crunchy|souffl[ée]|croustill)", re.IGNORECASE)
_SALAD = re.compile(r"\b(salad|salade|fries|frites|tempura)\b", re.IGNORECASE)


class Kept(StrEnum):
    """Where a portion waits."""

    FRIDGE = "fridge"
    FREEZER = "freezer"


class KeepNote(StrEnum):
    """What to know before cooking for several days."""

    RICE = "rice"
    FISH = "fish"
    CRISP = "crisp"
    FREEZER = "freezer"


@dataclass(frozen=True)
class Keeping:
    """How long a dish may wait."""

    fridge_days: int
    notes: tuple[KeepNote, ...]


@dataclass(frozen=True)
class Dish:
    """The words of a recipe that the rules read."""

    title: str
    lines: Sequence[str]
    steps: Sequence[str]

    @classmethod
    def of(cls, version: RecipeVersion) -> Self:
        """Take them from a recipe."""
        return cls(
            version.title,
            [line.text for line in version.ingredients],
            [step.instruction for step in version.steps],
        )


def read_keeping(dish: Dish) -> Keeping | None:
    """Say how long a dish may wait, or nothing when it must be eaten at once."""
    words = "\n".join([dish.title, *dish.lines, *dish.steps])
    if _RAW_DISH.search(dish.title) or _RAW.search(words):
        return None
    if not any(_HEAT.search(step) for step in dish.steps):
        return None
    found = {note for line in dish.lines for note in _read_line(line)}
    if _CRISP.search(words) or _SALAD.search(dish.title):
        found.add(KeepNote.CRISP)
    short = found & {KeepNote.RICE, KeepNote.FISH}
    notes = tuple(note for note in KeepNote if note in found)
    return Keeping(SHORT_FRIDGE_DAYS if short else FRIDGE_DAYS, notes)


def _read_line(line: str) -> list[KeepNote]:
    words = set(words_of(line))
    notes = []
    if "rice" in words and not words & _NOT_RICE:
        notes.append(KeepNote.RICE)
    if read_foods(line).groups & _FISH and not words & _NOT_FISH:
        notes.append(KeepNote.FISH)
    if words & _FREEZES_BADLY:
        notes.append(KeepNote.FREEZER)
    return notes


def place(keeping: Keeping, cooked_on: date, day: date) -> Kept | None:
    """Say where the portion of a day waits. Nothing: it is eaten when it is cooked."""
    days = (day - cooked_on).days
    if days == 0:
        return None
    return Kept.FRIDGE if days <= keeping.fridge_days else Kept.FREEZER
