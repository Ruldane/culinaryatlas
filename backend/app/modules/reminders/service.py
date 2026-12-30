"""What to do tonight for the meals of the next days."""

from collections.abc import Iterator, Sequence
from datetime import date, datetime, timedelta
from uuid import UUID

from sqlalchemy import ColumnElement, and_, or_, select
from sqlalchemy.orm import Session, selectinload

from app.modules.catalog.foods import FoodGroup, read_foods
from app.modules.catalog.keeping import Kept
from app.modules.catalog.matching import Kitchen
from app.modules.catalog.models import Recipe, RecipeVersion
from app.modules.catalog.reading import is_public
from app.modules.homes.sharing import people_of
from app.modules.household import pantry
from app.modules.notifications.models import Kind
from app.modules.notifications.service import notify
from app.modules.planning import plan
from app.modules.planning.models import MealPlanEntry
from app.modules.planning.schemas import Meal, Period
from app.modules.reminders.rules import Early, EarlyKind, read_line, read_step
from app.modules.reminders.schemas import Reminder

# The meals of the next days that are read. A salt cod asks for two days.
AHEAD = timedelta(days=9)
SOONEST = timedelta(days=3)
# The worker speaks from here, by the clock of the server.
EVENING = 14
# Peas and bread go in the pot or the oven as they are.
SLOW_TO_THAW = {
    *(FoodGroup.MEAT, FoodGroup.PORK, FoodGroup.FISH),
    *(FoodGroup.CRUSTACEANS, FoodGroup.MOLLUSCS),
}

Found = tuple[int | None, Early]


def list_reminders(db: Session, user_id: UUID, day: date) -> list[Reminder]:
    """Return what the meals of the next days ask for, in the order of the days."""
    period = Period(start=day, end=day + AHEAD)
    frozen = [item.name for item in pantry.list_items(db, user_id) if item.frozen]
    found = []
    seen = set()
    for entry, slug, version in plan.read_plan(db, user_id, period, by_cooking=True):
        # Several meals, one cooking: the beans are soaked once.
        cooking = (entry.batch_id or entry.id, entry.recipe_id)
        if version is None or cooking in seen:
            continue
        seen.add(cooking)
        cooked_on = entry.cooked_on or entry.day
        meal = plan.describe(entry, slug, version).model_copy(update={"day": cooked_on})
        found += [_remind(early, step, meal, day) for step, early in read_recipe(version, frozen)]
    for entry, slug, version in plan.read_plan(db, user_id, period):
        if version and entry.kept == Kept.FREEZER:
            thaw = Early(EarlyKind.THAW, 1, must=True, text=version.title)
            found.append(_remind(thaw, None, plan.describe(entry, slug, version), day))
    # What is only better, and too late, is no use to anyone.
    useful = [one for one in found if one.must or not one.late]
    return sorted(useful, key=lambda one: (one.due, not one.must))


def _remind(early: Early, step: int | None, meal: Meal, day: date) -> Reminder:
    due = meal.day - timedelta(days=early.days)
    return Reminder(
        due=due,
        kind=early.kind,
        must=early.must,
        late=due < day,
        text=early.text,
        step=step,
        meal=meal,
    )


def read_recipe(version: RecipeVersion, frozen: Sequence[str]) -> Iterator[Found]:
    """Say what one recipe asks for before its day."""
    kinds = set()
    for number, step in enumerate(version.steps, 1):
        early = read_step(step.instruction, step.duration_seconds)
        if early:
            kinds.add(early.kind)
            yield number, early
    freezer = {name: Kitchen([name]) for name in frozen if SLOW_TO_THAW & read_foods(name).groups}
    for line in version.ingredients:
        early = read_line(line.text)
        if early is None:
            name = next((name for name, kitchen in freezer.items() if kitchen.has(line.text)), None)
            early = Early(EarlyKind.THAW, 1, must=True, text=name) if name else None
        # The step that soaks the beans already said it.
        if early and early.kind not in kinds:
            yield None, early


def _is_soon(day: date) -> ColumnElement[bool]:
    """Choose the meals to cook soon, and the portions that leave the freezer tonight."""
    tomorrow = day + timedelta(days=1)
    return or_(
        MealPlanEntry.kept.is_(None) & MealPlanEntry.day.between(tomorrow, day + SOONEST),
        and_(MealPlanEntry.kept == Kept.FREEZER, MealPlanEntry.day == tomorrow),
    )


def tell_people(db: Session, now: datetime) -> None:
    """Add a line to the news of each home on the evening before. Each meal once."""
    if now.hour < EVENING:
        return
    day = now.date()
    rows = db.execute(
        select(MealPlanEntry, RecipeVersion)
        .join(Recipe, (Recipe.id == MealPlanEntry.recipe_id) & is_public())
        .join(RecipeVersion, RecipeVersion.id == Recipe.published_version_id)
        .where(
            _is_soon(day),
            MealPlanEntry.reminded_at.is_(None),
        )
        .options(selectinload(RecipeVersion.steps), selectinload(RecipeVersion.ingredients))
        .with_for_update(of=MealPlanEntry, skip_locked=True)
    )
    for entry, version in rows.all():
        frozen = [item.name for item in pantry.list_items(db, entry.user_id) if item.frozen]
        if entry.kept is None and not any(
            early.must and entry.day - timedelta(days=early.days) <= day
            for _, early in read_recipe(version, frozen)
        ):
            continue
        entry.reminded_at = now
        for person in people_of(db, entry.user_id):
            notify(db, person, Kind.REMINDER, recipe_id=entry.recipe_id)
