"""The meals to come. Every function takes a person, and stays within their home."""

from collections.abc import Sequence
from datetime import date
from uuid import UUID

from sqlalchemy import case, func, select
from sqlalchemy.orm import Session, selectinload

from app.core.errors import ApiError
from app.modules.catalog.keeping import SHORT_FRIDGE_DAYS, Dish, Keeping, Kept, place, read_keeping
from app.modules.catalog.models import Recipe, RecipeVersion
from app.modules.catalog.reading import is_public, summarize
from app.modules.homes.sharing import is_ours, live_together
from app.modules.household.pantry import today
from app.modules.household.preferences import read_preferences
from app.modules.planning.models import MealPlanEntry, Slot
from app.modules.planning.schemas import Meal, MealBatch, MealChange, NewMeal, Period

MOST_MEALS_A_DAY = 20
_SLOT_ORDER = case({slot.value: place for place, slot in enumerate(Slot)}, value=MealPlanEntry.slot)

# A portion that waits was bought and prepared with the others.
COOKING_DAY = func.coalesce(MealPlanEntry.cooked_on, MealPlanEntry.day)

Planned = tuple[MealPlanEntry, str | None, RecipeVersion | None]


def read_plan(
    db: Session, user_id: UUID, period: Period, *, by_cooking: bool = False
) -> Sequence[Planned]:
    """Return the meals of a period, or those that are cooked then.

    The recipe of a meal is absent when it was hidden.
    """
    day = COOKING_DAY if by_cooking else MealPlanEntry.day
    rows = db.execute(
        select(MealPlanEntry, Recipe.slug, RecipeVersion)
        .outerjoin(Recipe, (Recipe.id == MealPlanEntry.recipe_id) & is_public())
        .outerjoin(RecipeVersion, RecipeVersion.id == Recipe.published_version_id)
        .where(
            is_ours(MealPlanEntry.user_id, user_id),
            day.between(period.start, period.end),
        )
        .order_by(MealPlanEntry.day, _SLOT_ORDER, MealPlanEntry.id)
        .options(selectinload(RecipeVersion.countries), selectinload(RecipeVersion.photo))
    )
    return [(entry, slug, version) for entry, slug, version in rows]


def describe(entry: MealPlanEntry, slug: str | None, version: RecipeVersion | None) -> Meal:
    """Return a meal as the plan shows it."""
    recipe = summarize(slug, version) if slug and version else None
    return Meal(
        id=entry.id,
        day=entry.day,
        slot=Slot(entry.slot),
        servings=entry.servings,
        recipe=recipe,
        batch=_describe_batch(entry),
    )


def _describe_batch(entry: MealPlanEntry) -> MealBatch | None:
    if entry.batch_id is None or entry.cooked_on is None:
        return None
    kept = Kept(entry.kept) if entry.kept else None
    return MealBatch(
        id=entry.batch_id, cooked_on=entry.cooked_on, kept=kept, cooks=entry.cooks or 0
    )


def add_meal(db: Session, user_id: UUID, meal: NewMeal) -> Meal:
    """Plan a recipe, for the whole household when nothing else is said."""
    row = db.execute(
        select(Recipe, RecipeVersion)
        .join(RecipeVersion, RecipeVersion.id == Recipe.published_version_id)
        .where(Recipe.slug == meal.slug, is_public())
    ).one_or_none()
    if row is None:
        raise ApiError(404, "not_found", "This recipe does not exist.")
    recipe, version = row
    same_day = is_ours(MealPlanEntry.user_id, user_id) & (MealPlanEntry.day == meal.day)
    count = db.scalar(select(func.count()).select_from(MealPlanEntry).where(same_day)) or 0
    if count >= MOST_MEALS_A_DAY:
        raise ApiError(409, "day_full", "This day has too many meals.")
    servings = meal.servings or read_preferences(db, user_id).household_size or version.servings
    entry = MealPlanEntry(
        user_id=user_id,
        recipe_id=recipe.id,
        day=meal.day,
        slot=meal.slot,
        servings=servings if version.servings else None,
    )
    db.add(entry)
    db.flush()
    return describe(entry, recipe.slug, version)


def find_meal(db: Session, user_id: UUID, entry_id: UUID) -> MealPlanEntry:
    """Return a meal of this home. That of another does not exist."""
    entry = db.get(MealPlanEntry, entry_id)
    if entry is None or not live_together(db, user_id, entry.user_id):
        raise ApiError(404, "not_found", "This meal is not planned.")
    return entry


def change_meal(db: Session, entry: MealPlanEntry, change: MealChange) -> Meal:
    """Move a meal, or cook it for more people."""
    values = change.model_dump(exclude_unset=True)
    if entry.servings is None:
        values.pop("servings", None)
    if values.get("day", entry.day) != entry.day:
        entry.reminded_at = None
        entry.kept = _find_place(db, entry, values["day"])
    for name, value in values.items():
        setattr(entry, name, value)
    db.flush()
    # The whole cooking may have changed.
    db.expire(entry, ["cooks"])
    period = Period(start=entry.day, end=entry.day)
    rows = read_plan(db, entry.user_id, period)
    return next(describe(*row) for row in rows if row[0].id == entry.id)


def _find_place(db: Session, entry: MealPlanEntry, day: date) -> str | None:
    """Say where a portion waits until another day. Too long in the fridge is refused."""
    if entry.cooked_on is None:
        return None
    if day < entry.cooked_on:
        raise ApiError(409, "before_cooking", "This portion is not cooked yet on that day.")
    recipe = db.get(Recipe, entry.recipe_id)
    version = db.get(RecipeVersion, recipe.published_version_id) if recipe else None
    keeping = read_keeping(Dish.of(version)) if version else None
    # The recipe has changed since: the shortest delay.
    kept = place(keeping or Keeping(SHORT_FRIDGE_DAYS, ()), entry.cooked_on, day)
    if kept is Kept.FREEZER and entry.kept != Kept.FREEZER and entry.cooked_on < today():
        raise ApiError(409, "leftover_too_late", "It should have been frozen when it was cooked.")
    return kept
