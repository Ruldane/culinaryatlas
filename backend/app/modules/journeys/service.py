"""Follow the road with what the journal says."""

from datetime import date, timedelta
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.errors import ApiError
from app.modules.accounts.models import User
from app.modules.catalog.matching import LeftOut, allows
from app.modules.catalog.models import (
    Country,
    Recipe,
    RecipeCountry,
    RecipeSearch,
    RecipeVersion,
)
from app.modules.catalog.reading import find_public, is_public, summarize
from app.modules.catalog.schemas import RecipeSummary
from app.modules.household.pantry import today
from app.modules.household.preferences import read_preferences
from app.modules.journal.models import CookedMeal
from app.modules.journal.schemas import NewCookedMeal
from app.modules.journal.service import add_meal
from app.modules.journeys.models import Journey
from app.modules.journeys.route import plan_road
from app.modules.journeys.schemas import (
    Dinner,
    JourneyDinner,
    JourneyPage,
    JourneyState,
    Stop,
)

PROPOSED = 3


def read_page(db: Session, user_id: UUID) -> JourneyPage:
    """Return the journey of a person, if there is one."""
    journey = _find(db, user_id)
    return JourneyPage(journey=read_state(db, journey) if journey else None, ready=len(_plan(db)))


def find_journey(db: Session, user_id: UUID) -> Journey:
    """Return the journey, which must exist."""
    journey = _find(db, user_id)
    if journey is None:
        raise ApiError(404, "not_found", "No journey has started.")
    return journey


def start_journey(db: Session, user: User, started_on: date) -> JourneyPage:
    """Leave today. One journey at a time."""
    # One day of margin: it is already tomorrow in some time zones.
    if abs(started_on - today()) > timedelta(days=1):
        raise ApiError(422, "invalid_request", "A journey starts today.", fields=["started_on"])
    db.get_one(User, user.id, with_for_update={"of": User})
    if _find(db, user.id):
        raise ApiError(409, "journey_running", "A journey has already started.")
    stops = _plan(db)
    if not stops:
        raise ApiError(409, "no_road", "No country has a recipe yet.")
    db.add(Journey(user_id=user.id, started_on=started_on, stops=stops))
    db.flush()
    return read_page(db, user.id)


def add_dinner(db: Session, user_id: UUID, dinner: JourneyDinner) -> JourneyPage:
    """Write a dinner in the journal, when its country is on the road."""
    journey = find_journey(db, user_id)
    _, version = find_public(db, dinner.slug)
    if not {country.code for country in version.countries} & set(journey.stops):
        raise ApiError(409, "not_on_the_road", "This country is not on the road.")
    if dinner.cooked_on < journey.started_on:
        raise ApiError(422, "invalid_request", "It was before the departure.", fields=["cooked_on"])
    add_meal(db, user_id, NewCookedMeal(**dinner.model_dump()))
    return read_page(db, user_id)


def read_meals(db: Session, journey: Journey) -> dict[str, CookedMeal]:
    """Return the first dish of each stop since the departure."""
    meals = db.scalars(
        select(CookedMeal)
        .where(CookedMeal.user_id == journey.user_id, CookedMeal.cooked_on >= journey.started_on)
        .order_by(CookedMeal.cooked_on, CookedMeal.id)
    )
    found: dict[str, CookedMeal] = {}
    for meal in meals:
        for code in meal.countries:
            if code in journey.stops:
                found.setdefault(code, meal)
    return found


def read_state(db: Session, journey: Journey) -> JourneyState:
    """Return the road, the dinners, and what to cook next."""
    names = {country.code: country.name for country in db.scalars(select(Country))}
    meals = read_meals(db, journey)
    stops = [
        Stop(
            code=code,
            name=names[code],
            place=place,
            dinner=Dinner(title=meal.title, cooked_on=meal.cooked_on)
            if (meal := meals.get(code))
            else None,
        )
        for place, code in enumerate(journey.stops, start=1)
    ]
    following = next((stop for stop in stops if stop.dinner is None), None)
    return JourneyState(
        started_on=journey.started_on,
        cooked=len(meals),
        finished_on=None if following else max(meal.cooked_on for meal in meals.values()),
        stops=stops,
        next=following,
        recipes=_propose(db, journey.user_id, following.code) if following else [],
    )


def _find(db: Session, user_id: UUID) -> Journey | None:
    return db.scalar(select(Journey).where(Journey.user_id == user_id))


def _plan(db: Session) -> list[str]:
    codes = db.scalars(
        select(RecipeCountry.country_code)
        .join(Recipe, Recipe.published_version_id == RecipeCountry.version_id)
        .where(is_public())
        .distinct()
    )
    return plan_road(set(codes))


def _propose(db: Session, user_id: UUID, code: str) -> list[RecipeSummary]:
    """Return dishes of a country. What the person leaves out stays out."""
    saved = read_preferences(db, user_id)
    left_out = LeftOut(frozenset(saved.excluded_groups), frozenset(saved.excluded_foods))
    rows = db.execute(
        select(Recipe.slug, RecipeVersion)
        .join(RecipeVersion, RecipeVersion.id == Recipe.published_version_id)
        .join(RecipeSearch, RecipeSearch.recipe_id == Recipe.id)
        .where(is_public(), allows(left_out), RecipeVersion.countries.any(Country.code == code))
        .order_by(Recipe.published_at, Recipe.id)
        .limit(PROPOSED)
        .options(selectinload(RecipeVersion.countries), selectinload(RecipeVersion.photo))
    )
    return [summarize(slug, version) for slug, version in rows]
