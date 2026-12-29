"""The countries that a person has cooked, read from the journal."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.modules.catalog.atlas import list_countries
from app.modules.catalog.matching import CANDIDATES, LeftOut, allows
from app.modules.catalog.models import Recipe, RecipeSearch, RecipeVersion
from app.modules.catalog.reading import is_public, summarize
from app.modules.catalog.schemas import CountryItem, RecipeSummary
from app.modules.household.preferences import read_preferences
from app.modules.journal.models import CookedMeal
from app.modules.journal.schemas import ContinentProgress, Passport, Stamp

NEXT = 3
DISHES = 4


def read_passport(db: Session, user_id: UUID) -> Passport:
    """Return the stamps, the progress of each continent, and three ways to go on."""
    countries = {country.code: country for country in list_countries(db)}
    stamps: dict[str, Stamp] = {}
    meals = db.execute(
        select(CookedMeal.title, CookedMeal.countries, CookedMeal.cooked_on)
        .where(CookedMeal.user_id == user_id)
        .order_by(CookedMeal.cooked_on, CookedMeal.id)
    )
    for title, codes, day in meals:
        for code in codes:
            place = countries[code]
            stamp = stamps.setdefault(
                code,
                Stamp(
                    code=code,
                    name=place.name,
                    continent=place.continent,
                    times=0,
                    first_on=day,
                    dishes=[],
                ),
            )
            stamp.times += 1
            if title not in stamp.dishes and len(stamp.dishes) < DISHES:
                stamp.dishes.append(title)
    newest = sorted(stamps.values(), key=lambda stamp: (stamp.first_on, stamp.name), reverse=True)
    return Passport(
        stamps=newest,
        continents=_measure(countries, set(stamps)),
        next=_find_next(db, user_id, set(stamps)),
    )


def _measure(countries: dict[str, CountryItem], cooked: set[str]) -> list[ContinentProgress]:
    continents: dict[str, ContinentProgress] = {}
    for code, country in countries.items():
        if country.recipe_count or code in cooked:
            progress = continents.setdefault(
                country.continent, ContinentProgress(name=country.continent, cooked=0, total=0)
            )
            progress.total += 1
            progress.cooked += code in cooked
    return sorted(continents.values(), key=lambda one: one.name)


def _find_next(db: Session, user_id: UUID, cooked: set[str]) -> list[RecipeSummary]:
    """Return recipes of new countries, one for each. What the person leaves out stays out."""
    saved = read_preferences(db, user_id)
    left_out = LeftOut(frozenset(saved.excluded_groups), frozenset(saved.excluded_foods))
    rows = db.execute(
        select(Recipe.slug, RecipeVersion)
        .join(RecipeVersion, RecipeVersion.id == Recipe.published_version_id)
        .join(RecipeSearch, RecipeSearch.recipe_id == Recipe.id)
        .where(
            is_public(),
            allows(left_out),
            RecipeVersion.countries.any(),
        )
        .order_by(Recipe.published_at.desc(), Recipe.id.desc())
        .limit(CANDIDATES)
        .options(selectinload(RecipeVersion.countries), selectinload(RecipeVersion.photo))
    )
    found: list[RecipeSummary] = []
    seen = set(cooked)
    for slug, version in rows:
        codes = {country.code for country in version.countries}
        if len(found) < NEXT and not codes & seen:
            found.append(summarize(slug, version))
            seen |= codes
    return found
