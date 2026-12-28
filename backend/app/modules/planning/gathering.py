"""Turn planned meals into lines to buy. Only rules: the same meals always give the same list."""

from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from decimal import Decimal

from app.modules.catalog.foods import is_staple, read_foods
from app.modules.catalog.matching import Kitchen
from app.modules.catalog.models import RecipeVersion
from app.modules.household.models import PantryItem
from app.modules.household.pantry import key_of
from app.modules.planning.amounts import Amount, add_up, take_away
from app.modules.planning.models import AtHome

# It comes from the tap.
NEVER_BOUGHT = {"water", "ice"}


@dataclass
class Need:
    """One ingredient, as all the meals together ask for it."""

    name: str
    text: str
    amounts: list[Amount] = field(default_factory=list)
    sources: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class Line:
    """One line of the list."""

    name: str
    amount: Amount | None
    sources: list[str]
    at_home: AtHome | None


def _gather(meals: Iterable[tuple[int | None, RecipeVersion]]) -> dict[str, Need]:
    """Put together the lines with the same words. "Shallot" and "onion" stay apart."""
    needs: dict[str, Need] = {}
    for servings, version in meals:
        factor = Decimal(servings) / version.servings if servings and version.servings else 1
        for line in version.ingredients:
            if set(read_foods(line.name).foods) <= NEVER_BOUGHT:
                continue
            need = needs.setdefault(key_of(line.name), Need(line.name, line.text))
            if version.title not in need.sources:
                need.sources.append(version.title)
            # Too much is easier to live with than too little.
            quantity = line.quantity_max or line.quantity
            if quantity:
                need.amounts.append(Amount(quantity * factor, line.unit))
    return needs


def _amounts(items: Iterable[PantryItem]) -> list[Amount]:
    return [Amount(item.quantity, item.unit) for item in items if item.quantity]


def make_lines(
    meals: Iterable[tuple[int | None, RecipeVersion]], pantry: Sequence[PantryItem]
) -> list[Line]:
    """Return what to buy, and what to check at home first."""
    kitchen = Kitchen(item.name for item in pantry)
    lines = []
    for key, need in _gather(meals).items():
        same = [item for item in pantry if item.key == key]
        at_home = _amounts(same)
        amounts: list[Amount | None] = [*add_up(need.amounts)] or [None]
        for amount in amounts:
            left = take_away(amount, at_home) if amount else None
            place: AtHome | None = None
            if is_staple(read_foods(need.name).foods):
                place = AtHome.STAPLE
            elif (amount and not left) or (left == amount and kitchen.has(need.text)):
                place = AtHome.PANTRY
            lines.append(Line(need.name, amount if place else left, need.sources, place))
    return lines
