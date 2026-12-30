"""Cook once, and spread the dishes over the week."""

from collections.abc import Sequence
from datetime import date, timedelta
from uuid import UUID, uuid4

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session, selectinload

from app.core.errors import ApiError
from app.modules.batches.schemas import MOST_DAYS, BatchDish, BatchMeal, BatchPlan, NewBatch
from app.modules.catalog.keeping import Dish, Keeping, place, read_keeping
from app.modules.catalog.models import Recipe, RecipeVersion
from app.modules.catalog.reading import is_public, summarize
from app.modules.homes.sharing import is_ours
from app.modules.planning.models import MealPlanEntry
from app.modules.planning.plan import MOST_MEALS_A_DAY, describe
from app.modules.planning.schemas import Meal

Cooked = tuple[Recipe, RecipeVersion, Keeping]


def preview(db: Session, user_id: UUID, wanted: NewBatch) -> BatchPlan:
    """Say what would be eaten when, and where it waits."""
    cooked = _read(db, wanted.slugs)
    days = wanted.days or _choose_days(db, user_id, wanted)
    turns = [cooked[number % len(cooked)] for number in range(wanted.meals)]
    return BatchPlan(
        dishes=[
            BatchDish(
                recipe=summarize(recipe.slug, version),
                servings=wanted.people * turns.count((recipe, version, keeping)),
                fridge_days=keeping.fridge_days,
                notes=list(keeping.notes),
            )
            for recipe, version, keeping in cooked
        ],
        meals=[
            BatchMeal(
                slug=recipe.slug,
                title=version.title,
                day=day,
                kept=place(keeping, wanted.cooked_on, day),
            )
            for (recipe, version, keeping), day in zip(turns, days, strict=True)
        ],
    )


def keep(db: Session, user_id: UUID, wanted: NewBatch) -> list[Meal]:
    """Put these meals in the plan of the home."""
    meals = preview(db, user_id, wanted).meals
    _check_room(db, user_id, [meal.day for meal in meals])
    dishes = {recipe.slug: (recipe, version) for recipe, version, _ in _read(db, wanted.slugs)}
    batch_id = uuid4()
    entries = [
        MealPlanEntry(
            user_id=user_id,
            recipe_id=dishes[meal.slug][0].id,
            day=meal.day,
            slot=wanted.slot,
            servings=wanted.people,
            batch_id=batch_id,
            cooked_on=wanted.cooked_on,
            kept=meal.kept,
        )
        for meal in meals
    ]
    db.add_all(entries)
    db.flush()
    return [
        describe(entry, meal.slug, dishes[meal.slug][1])
        for entry, meal in zip(entries, meals, strict=True)
    ]


def remove(db: Session, user_id: UUID, batch_id: UUID) -> None:
    """Take all the meals of one cooking out of the plan."""
    ours = MealPlanEntry.batch_id == batch_id, is_ours(MealPlanEntry.user_id, user_id)
    if not db.scalars(delete(MealPlanEntry).where(*ours).returning(MealPlanEntry.id)).all():
        raise ApiError(404, "not_found", "This cooking is not planned.")


def _read(db: Session, slugs: Sequence[str]) -> list[Cooked]:
    rows = db.execute(
        select(Recipe, RecipeVersion)
        .join(RecipeVersion, RecipeVersion.id == Recipe.published_version_id)
        .where(Recipe.slug.in_(slugs), is_public())
        .options(selectinload(RecipeVersion.ingredients), selectinload(RecipeVersion.steps))
    )
    found = {recipe.slug: (recipe, version) for recipe, version in rows}
    cooked = []
    for slug in slugs:
        if slug not in found:
            raise ApiError(404, "not_found", "This recipe does not exist.")
        recipe, version = found[slug]
        if version.servings is None:
            raise ApiError(409, "no_servings", "This recipe does not say how many it serves.")
        keeping = read_keeping(Dish.of(version))
        if keeping is None:
            raise ApiError(409, "not_for_later", "This dish must be eaten at once.")
        cooked.append((recipe, version, keeping))
    return cooked


def _choose_days(db: Session, user_id: UUID, wanted: NewBatch) -> list[date]:
    """Take free days, and never the same dish two days in a row."""
    last = wanted.cooked_on + timedelta(days=MOST_DAYS)
    taken = set(
        db.scalars(
            select(MealPlanEntry.day).where(
                is_ours(MealPlanEntry.user_id, user_id),
                MealPlanEntry.slot == wanted.slot,
                MealPlanEntry.day.between(wanted.cooked_on, last),
            )
        )
    )
    step = timedelta(days=1 if len(wanted.slugs) > 1 else 2)
    days = [wanted.cooked_on]
    while len(days) < wanted.meals:
        day = days[-1] + step
        while day in taken:
            day += timedelta(days=1)
        if day > last:
            raise ApiError(409, "no_free_day", "The next four weeks are full.")
        days.append(day)
    return days


def _check_room(db: Session, user_id: UUID, days: Sequence[date]) -> None:
    full = (
        select(MealPlanEntry.day)
        .where(is_ours(MealPlanEntry.user_id, user_id), MealPlanEntry.day.in_(days))
        .group_by(MealPlanEntry.day)
        .having(func.count() >= MOST_MEALS_A_DAY)
    )
    if db.scalar(full.limit(1)) is not None:
        raise ApiError(409, "day_full", "This day has too many meals.")
