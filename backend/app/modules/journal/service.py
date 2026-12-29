"""Keep what was cooked. Every function takes the owner, and never touches the rows of others."""

from datetime import date, timedelta
from uuid import UUID

from sqlalchemy import func, select, tuple_
from sqlalchemy.orm import Session, selectinload

from app.core.errors import ApiError
from app.modules.catalog.models import Recipe, RecipeVersion
from app.modules.catalog.reading import is_public, summarize
from app.modules.household.pantry import today
from app.modules.journal.models import CookedMeal
from app.modules.journal.schemas import CookedMealChange, Journal, JournalEntry, NewCookedMeal

PAGE = 30
MOST_MEALS = 5000


def _check_day(day: date) -> None:
    # One day of margin: it is already tomorrow in some time zones.
    if day > today() + timedelta(days=1):
        raise ApiError(422, "invalid_request", "This day is still to come.", fields=["cooked_on"])


def add_meal(db: Session, user_id: UUID, meal: NewCookedMeal) -> JournalEntry:
    """Write down a dish."""
    _check_day(meal.cooked_on)
    row = db.execute(
        select(Recipe, RecipeVersion)
        .join(RecipeVersion, RecipeVersion.id == Recipe.published_version_id)
        .where(Recipe.slug == meal.slug, is_public())
    ).one_or_none()
    if row is None:
        raise ApiError(404, "not_found", "This recipe does not exist.")
    count = select(func.count()).select_from(CookedMeal).where(CookedMeal.user_id == user_id)
    if (db.scalar(count) or 0) >= MOST_MEALS:
        raise ApiError(409, "journal_full", "This journal holds too many dishes.")
    recipe, version = row
    entry = CookedMeal(
        user_id=user_id,
        recipe_id=recipe.id,
        title=version.title,
        countries=[country.code for country in version.countries],
        **meal.model_dump(exclude={"slug"}),
    )
    db.add(entry)
    db.flush()
    return _describe(entry, recipe.slug, version)


def read_journal(
    db: Session, user_id: UUID, slug: str | None = None, before: UUID | None = None
) -> Journal:
    """Return a page of the journal, for one recipe or for all."""
    query = (
        select(CookedMeal, Recipe.slug, RecipeVersion)
        .outerjoin(Recipe, (Recipe.id == CookedMeal.recipe_id) & is_public())
        .outerjoin(RecipeVersion, RecipeVersion.id == Recipe.published_version_id)
        .where(CookedMeal.user_id == user_id)
        .order_by(CookedMeal.cooked_on.desc(), CookedMeal.id.desc())
        .limit(PAGE + 1)
        .options(selectinload(RecipeVersion.countries), selectinload(RecipeVersion.photo))
    )
    if slug:
        query = query.where(Recipe.slug == slug)
    if before:
        last = find_meal(db, user_id, before)
        query = query.where(
            tuple_(CookedMeal.cooked_on, CookedMeal.id) < tuple_(last.cooked_on, last.id)
        )
    rows = [_describe(entry, found, version) for entry, found, version in db.execute(query)]
    more = len(rows) > PAGE
    return Journal(items=rows[:PAGE], next_before=rows[PAGE - 1].id if more else None)


def find_meal(db: Session, user_id: UUID, entry_id: UUID) -> CookedMeal:
    """Return a dish of this person. That of someone else does not exist."""
    entry = db.get(CookedMeal, entry_id)
    if entry is None or entry.user_id != user_id:
        raise ApiError(404, "not_found", "This is not in the journal.")
    return entry


def change_meal(db: Session, entry: CookedMeal, change: CookedMealChange) -> JournalEntry:
    """Change the fields that were sent."""
    values = change.model_dump(exclude_unset=True)
    if "cooked_on" in values:
        _check_day(values["cooked_on"])
    for name, value in values.items():
        setattr(entry, name, value)
    db.flush()
    row = db.execute(
        select(Recipe.slug, RecipeVersion)
        .join(RecipeVersion, RecipeVersion.id == Recipe.published_version_id)
        .where(Recipe.id == entry.recipe_id, is_public())
    ).one_or_none()
    return _describe(entry, row[0], row[1]) if row else _describe(entry, None, None)


def _describe(entry: CookedMeal, slug: str | None, version: RecipeVersion | None) -> JournalEntry:
    return JournalEntry(
        id=entry.id,
        title=entry.title,
        cooked_on=entry.cooked_on,
        rating=entry.rating,
        note=entry.note,
        next_time=entry.next_time,
        recipe=summarize(slug, version) if slug and version else None,
    )
