"""Plan the week around what will not wait."""

from collections.abc import Sequence
from datetime import date, timedelta
from uuid import UUID

from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.catalog.matching import Kitchen, LeftOut, Match, compare, find_candidates
from app.modules.homes.sharing import is_ours
from app.modules.household import pantry
from app.modules.household.models import PantryItem
from app.modules.household.preferences import read_preferences
from app.modules.planning.models import MealPlanEntry, Slot

# Beyond this many days, nothing is urgent.
HORIZON = 10
MOST_ITEMS = 12


class ExpiringFood(BaseModel):
    """Something of the pantry that has a date."""

    name: str
    expires_on: date


class WasteIdea(BaseModel):
    """A meal that uses it in time. Nothing is planned until the person agrees."""

    day: date
    match: Match
    saves: list[ExpiringFood]


class WastePlan(BaseModel):
    """Meals for the free evenings, and what no recipe could use in time."""

    ideas: list[WasteIdea]
    left: list[ExpiringFood]


def personal_limits(db: Session, user_id: UUID) -> LeftOut:
    """Return what this person leaves out."""
    saved = read_preferences(db, user_id)
    return LeftOut(frozenset(saved.excluded_groups), frozenset(saved.excluded_foods))


def plan_week(db: Session, user_id: UUID, start: date, days: int) -> WastePlan:
    """Give each free evening the recipe that saves the most, the most urgent first."""
    items = [item for item in pantry.list_items(db, user_id) if not pantry.is_past(item)]
    until = start + timedelta(days=HORIZON)
    urgent = [
        item for item in items if item.expires_on is not None and start <= item.expires_on < until
    ][:MOST_ITEMS]
    if not urgent:
        return WastePlan(ideas=[], left=[])
    have = [item.name for item in items]
    kitchen = Kitchen(have)
    found = find_candidates(
        db, [item.name for item in urgent], have, personal_limits(db, user_id), limit=120
    )
    matches = [compare(kitchen, slug, version) for slug, version in found]
    ideas: list[WasteIdea] = []
    for day in _free_evenings(db, user_id, start, days):
        fresh = [item for item in urgent if item.expires_on and item.expires_on >= day]
        used = {idea.match.recipe.slug for idea in ideas}
        best = _choose([match for match in matches if match.recipe.slug not in used], fresh, day)
        if best is None:
            continue
        match, saved = best
        ideas.append(WasteIdea(day=day, match=match, saves=[_name(item) for item in saved]))
        urgent = [item for item in urgent if item not in saved]
    return WastePlan(ideas=ideas, left=[_name(item) for item in urgent])


def _name(item: PantryItem) -> ExpiringFood:
    return ExpiringFood.model_validate({"name": item.name, "expires_on": item.expires_on})


def _free_evenings(db: Session, user_id: UUID, start: date, days: int) -> list[date]:
    period = [start + timedelta(days=number) for number in range(days)]
    taken = set(
        db.scalars(
            select(MealPlanEntry.day).where(
                is_ours(MealPlanEntry.user_id, user_id),
                MealPlanEntry.slot == Slot.DINNER,
                MealPlanEntry.day.between(period[0], period[-1]),
            )
        )
    )
    return [day for day in period if day not in taken]


def _choose(
    matches: Sequence[Match], fresh: Sequence[PantryItem], day: date
) -> tuple[Match, list[PantryItem]] | None:
    best: tuple[float, Match, list[PantryItem]] | None = None
    for match in matches:
        saved = [item for item in fresh if any(map(Kitchen([item.name]).has, match.have))]
        if not saved:
            continue
        # What goes first weighs the most. A long list to buy weighs against the dish.
        urgency = sum(1 / ((item.expires_on - day).days + 1) for item in saved if item.expires_on)
        score = urgency - 0.05 * len(match.missing)
        if best is None or score > best[0]:
            best = (score, match, saved)
    return (best[1], best[2]) if best else None
