"""Find the one thing to buy that opens the most recipes."""

from uuid import UUID

from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.modules.catalog.foods import read_foods
from app.modules.catalog.matching import Kitchen, compare, find_candidates
from app.modules.catalog.schemas import RecipeSummary
from app.modules.household import pantry
from app.modules.ideas.waste import personal_limits

LOOKED_AT = 300
MOST_BUYS = 6
SHOWN = 6


class NextBuy(BaseModel):
    """A food, and the dishes that it makes possible."""

    name: str
    count: int
    recipes: list[RecipeSummary]


class NextBuys(BaseModel):
    """What to buy first. `ready` recipes need nothing at all."""

    ready: int
    items: list[NextBuy]


def find_next_buys(db: Session, user_id: UUID) -> NextBuys:
    """Read the recipes that miss one single thing, and count what comes back the most."""
    have = [item.name for item in pantry.list_items(db, user_id) if not pantry.is_past(item)]
    if not have:
        return NextBuys(ready=0, items=[])
    kitchen, ready = Kitchen(have), 0
    buys: dict[tuple[str, ...], NextBuy] = {}
    found = find_candidates(db, have, have, personal_limits(db, user_id), limit=LOOKED_AT)
    for slug, version in found:
        match = compare(kitchen, slug, version)
        foods = {read_foods(name).foods for name in match.missing}
        if not foods and match.have:
            ready += 1
        if len(foods) != 1:
            continue
        (food,) = foods
        buy = buys.setdefault(food, NextBuy(name=" or ".join(food), count=0, recipes=[]))
        buy.count += 1
        if len(buy.recipes) < SHOWN:
            buy.recipes.append(match.recipe)
    best = sorted(buys.values(), key=lambda buy: (-buy.count, buy.name))
    return NextBuys(ready=ready, items=best[:MOST_BUYS])
