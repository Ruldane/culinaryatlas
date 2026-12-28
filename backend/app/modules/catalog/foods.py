"""Know what is in a food: allergens and other groups that people leave out.

The lists are checked by hand, and they never guess. A food that they do not know is "not
checked", which is different from "free of".
"""

import re
from dataclasses import dataclass
from enum import StrEnum
from functools import cache, lru_cache
from pathlib import Path

from app.modules.catalog.ingredient_names import singular
from app.modules.catalog.names import slugify


class FoodGroup(StrEnum):
    """The 14 allergens that the European Union asks to declare, then other groups."""

    GLUTEN = "gluten"
    CRUSTACEANS = "crustaceans"
    EGGS = "eggs"
    FISH = "fish"
    PEANUTS = "peanuts"
    SOY = "soy"
    MILK = "milk"
    NUTS = "nuts"
    CELERY = "celery"
    MUSTARD = "mustard"
    SESAME = "sesame"
    SULPHITES = "sulphites"
    LUPIN = "lupin"
    MOLLUSCS = "molluscs"
    MEAT = "meat"
    PORK = "pork"
    ALCOHOL = "alcohol"
    HONEY = "honey"


VARIES = "varies"
_MARKS = {"plain", VARIES}
_SILENT = "silent"
_LONGEST = 4


@dataclass(frozen=True)
class Food:
    """One food of the list, under its first name."""

    name: str
    groups: frozenset[FoodGroup]
    varies: bool


@dataclass(frozen=True)
class Reading:
    """What the words of one ingredient line say."""

    foods: tuple[str, ...]
    groups: frozenset[FoodGroup]
    # True when at least one food is in the list.
    known: bool
    # False when a word is unknown, or when the food changes from one maker to the next.
    checked: bool


@cache
def _load() -> tuple[dict[tuple[str, ...], Food], frozenset[str]]:
    """Return the foods by name, and the words that name no food."""
    foods: dict[tuple[str, ...], Food] = {}
    silent: set[str] = set()
    text = Path(__file__).with_name("foods.txt").read_text(encoding="utf-8")
    for line in re.sub(r"\n +", " ", text).splitlines():
        if not line or line.startswith("#"):
            continue
        labels, _, entries = line.partition(":")
        if labels == _SILENT:
            silent.update(entries.split())
            continue
        groups = frozenset(FoodGroup(label) for label in labels.split() if label not in _MARKS)
        for entry in entries.split(","):
            names = [name.strip() for name in entry.split("=")]
            food = Food(names[0], groups, VARIES in labels.split())
            for name in names:
                foods.setdefault(tuple(words_of(name)), food)
    return foods, frozenset(silent)


def words_of(text: str) -> list[str]:
    """Return the words of a line in the singular, without accents."""
    return [singular(word) for word in slugify(text).split("-") if word]


@lru_cache(20_000)
def read_foods(text: str) -> Reading:
    """Find every food of a line, "butter or oil" included. The longest names win."""
    known, silent = _load()
    words = words_of(text)
    found: list[Food] = []
    unknown: list[str] = []
    place = 0
    while place < len(words):
        for length in range(min(_LONGEST, len(words) - place), 0, -1):
            food = known.get(tuple(words[place : place + length]))
            if food:
                found.append(food)
                place += length
                break
        else:
            word = words[place]
            if word not in silent and not word[0].isdigit():
                unknown.append(word)
            place += 1
    names = [food.name for food in found] + ([" ".join(unknown)] if unknown else [])
    return Reading(
        foods=tuple(dict.fromkeys(names)),
        groups=frozenset(group for food in found for group in food.groups),
        known=bool(found),
        checked=bool(found) and not unknown and not any(food.varies for food in found),
    )


def same_food(wanted: tuple[str, ...], offered: tuple[str, ...]) -> bool:
    """Tell whether one of the two lines says nothing more than the other."""
    first, second = set(wanted), set(offered)
    return bool(first and second) and (first <= second or second <= first)


# In nearly every kitchen, so their absence is not worth a mention.
STAPLES = frozenset({"water", "salt", "black pepper", "oil", "sugar", "ice"})


def is_staple(foods: tuple[str, ...]) -> bool:
    """Tell whether a line asks only for what every kitchen has."""
    return bool(foods) and set(foods) <= STAPLES
