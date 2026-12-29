"""Compare the foods of the recipes with their dates."""

from collections import Counter
from collections.abc import Iterable, Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.errors import ApiError
from app.modules.catalog.foods import STAPLES
from app.modules.catalog.models import (
    Country,
    Recipe,
    RecipeCountry,
    RecipeSearch,
    RecipeVersion,
)
from app.modules.catalog.reading import is_public, summarize
from app.modules.catalog.schemas import CountryName
from app.modules.timetravel.history import (
    FIRST_YEAR,
    LAST_YEAR,
    Arrival,
    find_arrival,
    is_known,
    load_history,
    name_of,
    region_of,
)
from app.modules.timetravel.schemas import (
    CountryPast,
    CountryThen,
    FoodArrival,
    MissingFood,
    RecipeHistory,
    RecipePast,
    WorldPast,
)

SHOWN = 6


def read_world(db: Session) -> WorldPast:
    """Return, for each country, the years that its recipes had to wait for."""
    rows = db.execute(
        select(RecipeCountry.country_code, RecipeSearch.foods)
        .join(Recipe, Recipe.published_version_id == RecipeCountry.version_id)
        .join(RecipeSearch, RecipeSearch.recipe_id == Recipe.id)
        .where(is_public())
    )
    counts: Counter[str] = Counter()
    waits: dict[str, list[int]] = {}
    for code, foods in rows:
        counts[code] += 1
        years = [arrival.year for _, arrival in _arrivals(foods, code)]
        if years:
            waits.setdefault(code, []).append(max(years))
    return WorldPast(
        first_year=FIRST_YEAR,
        last_year=LAST_YEAR,
        countries=[
            CountryPast(code=code, recipe_count=count, waits_until=sorted(waits.get(code, [])))
            for code, count in sorted(counts.items())
        ],
    )


def read_country(db: Session, code: str, year: int) -> CountryThen:
    """Return what the sources say of the kitchen of a country in a year."""
    country = db.get(Country, code)
    region = region_of(code)
    if country is None or region is None:
        raise ApiError(404, "not_found", "This country does not exist.")
    rows = db.execute(
        select(Recipe.slug, RecipeVersion, RecipeSearch.foods)
        .join(RecipeVersion, RecipeVersion.id == Recipe.published_version_id)
        .join(RecipeSearch, RecipeSearch.recipe_id == Recipe.id)
        .where(is_public(), RecipeVersion.countries.any(Country.code == code))
        .order_by(RecipeVersion.title)
        .options(selectinload(RecipeVersion.countries), selectinload(RecipeVersion.photo))
    ).all()
    possible: list[tuple[str, RecipeVersion]] = []
    impossible: list[tuple[str, RecipeVersion]] = []
    missing: Counter[str] = Counter()
    late: dict[str, Arrival] = {}
    for slug, version, foods in rows:
        absent = {food: one for food, one in _arrivals(foods, code) if one.year > year}
        late |= absent
        missing.update(absent.keys())
        (impossible if absent else possible).append((slug, version))
    return CountryThen(
        country=CountryName.model_validate(country),
        region=load_history().regions[region].name,
        year=year,
        recipe_count=len(rows),
        possible_count=len(possible),
        missing=[
            MissingFood(**_describe(food, late[food]).model_dump(), recipe_count=count)
            for food, count in sorted(missing.items(), key=lambda one: (-one[1], one[0]))
        ],
        possible=[summarize(*one) for one in possible[:SHOWN]],
        impossible=[summarize(*one) for one in impossible[:SHOWN]],
    )


def read_recipe(db: Session, slug: str) -> RecipeHistory:
    """Return when the foods of a dish reached its countries."""
    row = db.execute(
        select(RecipeVersion, RecipeSearch.foods)
        .join(Recipe, Recipe.published_version_id == RecipeVersion.id)
        .join(RecipeSearch, RecipeSearch.recipe_id == Recipe.id)
        .where(Recipe.slug == slug, is_public())
    ).one_or_none()
    if row is None:
        raise ApiError(404, "not_found", "This recipe does not exist.")
    version, foods = row
    countries = []
    regions = load_history().regions
    for country in version.countries:
        found = sorted(_arrivals(foods, country.code), key=lambda one: (-one[1].year, one[0]))
        countries.append(
            RecipePast(
                country=CountryName.model_validate(country),
                region=regions[region].name if (region := region_of(country.code)) else "",
                possible_since=found[0][1].year if found else None,
                arrivals=[_describe(*one) for one in found],
            )
        )
    codes = [country.code for country in version.countries]
    unknown = {
        food for food in set(foods) - STAPLES if not all(is_known(food, code) for code in codes)
    }
    return RecipeHistory(countries=countries, not_known=sorted(unknown))


def _arrivals(foods: Iterable[str], code: str) -> Sequence[tuple[str, Arrival]]:
    found = ((food, find_arrival(food, code)) for food in set(foods))
    return [(food, arrival) for food, arrival in found if arrival]


def _describe(food: str, arrival: Arrival) -> FoodArrival:
    source = load_history().sources[arrival.source]
    return FoodArrival(
        food=food,
        name=name_of(food),
        year=arrival.year,
        precision=arrival.precision,
        note=arrival.note,
        source_title=source.title,
        source_publisher=source.publisher,
        source_url=source.url,
    )
