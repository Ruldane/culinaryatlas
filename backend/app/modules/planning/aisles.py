"""Say where a food is in a shop, so that nobody walks back for an onion."""

import re
from enum import StrEnum
from functools import cache
from pathlib import Path

from app.modules.catalog.foods import FoodGroup, read_foods


class Aisle(StrEnum):
    """The parts of a shop, in the order of a usual walk."""

    PRODUCE = "produce"
    BAKERY = "bakery"
    MEAT = "meat"
    FISH = "fish"
    DAIRY = "dairy"
    PANTRY = "pantry"
    SPICES = "spices"
    DRINKS = "drinks"
    OTHER = "other"


_BY_GROUP = (
    (Aisle.MEAT, {FoodGroup.MEAT, FoodGroup.PORK}),
    (Aisle.FISH, {FoodGroup.FISH, FoodGroup.CRUSTACEANS, FoodGroup.MOLLUSCS}),
    (Aisle.DAIRY, {FoodGroup.MILK, FoodGroup.EGGS}),
)


@cache
def _load() -> dict[str, Aisle]:
    text = Path(__file__).with_name("aisles.txt").read_text(encoding="utf-8")
    places: dict[str, Aisle] = {}
    for line in re.sub(r"\n +", " ", text).splitlines():
        if line and not line.startswith("#"):
            aisle, _, foods = line.partition(":")
            places |= {food.strip(): Aisle(aisle) for food in foods.split(",")}
    return places


def find_aisle(name: str) -> Aisle:
    """Return the place of the first food of a line."""
    reading = read_foods(name)
    if not reading.foods:
        return Aisle.OTHER
    listed = _load().get(reading.foods[0])
    if listed:
        return listed
    return next((aisle for aisle, groups in _BY_GROUP if groups & reading.groups), Aisle.OTHER)
