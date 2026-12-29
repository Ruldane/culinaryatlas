"""The meals to come. Every function takes a person, and stays within their home."""

from collections.abc import Sequence
from uuid import UUID

from sqlalchemy import case, func, select
from sqlalchemy.orm import Session, selectinload

from app.core.errors import ApiError
from app.modules.catalog.models import Recipe, RecipeVersion
from app.modules.catalog.reading import is_public, summarize
from app.modules.homes.sharing import is_ours, live_together
from app.modules.household.preferences import read_preferences
from app.modules.planning.models import MealPlanEntry, Slot
from app.modules.planning.schemas import Meal, MealChange, NewMeal, Period

MOST_MEALS_A_DAY = 20
_SLOT_ORDER = case({slot.value: place for place, slot in enumerate(Slot)}, value=MealPlanEntry.slot)

Planned = tuple[MealPlanEntry, str | None, RecipeVersion | None]


def read_plan(db: Session, user_id: UUID, period: Period) -> Sequence[Planned]:
    """Return the meals of a period. The recipe of a meal is absent when it was hidden."""
    rows = db.execute(
        select(MealPlanEntry, Recipe.slug, RecipeVersion)
        .outerjoin(Recipe, (Recipe.id == MealPlanEntry.recipe_id) & is_public())
        .outerjoin(RecipeVersion, RecipeVersion.id == Recipe.published_version_id)
        .where(
            is_ours(MealPlanEntry.user_id, user_id),
            MealPlanEntry.day.between(period.start, period.end),
        )
        .order_by(MealPlanEntry.day, _SLOT_ORDER, MealPlanEntry.id)
        .options(selectinload(RecipeVersion.countries), selectinload(RecipeVersion.photo))
    )
    return [(entry, slug, version) for entry, slug, version in rows]


def describe(entry: MealPlanEntry, slug: str | None, version: RecipeVersion | None) -> Meal:
    """Return a meal as the plan shows it."""
    recipe = summarize(slug, version) if slug and version else None
    return Meal(
        id=entry.id, day=entry.day, slot=Slot(entry.slot), servings=entry.servings, recipe=recipe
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
    for name, value in values.items():
        setattr(entry, name, value)
    db.flush()
    period = Period(start=entry.day, end=entry.day)
    rows = read_plan(db, entry.user_id, period)
    return next(describe(*row) for row in rows if row[0].id == entry.id)
