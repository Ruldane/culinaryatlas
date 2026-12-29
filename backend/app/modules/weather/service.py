"""Choose dishes from the countries that know this weather."""

from sqlalchemy import case, func, select
from sqlalchemy.orm import Session, selectinload

from app.modules.catalog.models import Country, Recipe, RecipeCountry, RecipeVersion
from app.modules.catalog.reading import is_public, summarize
from app.modules.catalog.schemas import RecipeSummary
from app.modules.weather.climate import Sky, find_same_sky, load_climate
from app.modules.weather.schemas import SameSky, WeatherPlate

COUNTRIES = 4
DISHES = 3
# Under this, a warm bowl comes first. Over the other one, what is fresh does.
COLD, HOT = 12, 24
_WARMING = ("soup", "main")
_FRESH = ("starter", "side")


def read_plate(db: Session, temperature: int, sky: Sky, month: int) -> WeatherPlate:
    """Return dishes of the countries where this month is usually like that."""
    names = {country.code: country.name for country in db.scalars(select(Country))}
    cooked = db.scalars(
        select(RecipeCountry.country_code)
        .join(Recipe, Recipe.published_version_id == RecipeCountry.version_id)
        .where(is_public())
        .distinct()
    )
    closest = find_same_sky(temperature, sky, month, set(cooked))[:COUNTRIES]
    climate = load_climate()
    return WeatherPlate(
        countries=[
            SameSky(
                code=code,
                name=names[code],
                temperature=usual.temperature,
                rain=usual.rain,
                recipes=_choose(db, code, temperature),
            )
            for code, usual in closest
        ],
        source=climate.source,
        credit=climate.credit,
        license=climate.license,
    )


def _choose(db: Session, code: str, temperature: int) -> list[RecipeSummary]:
    wanted = _WARMING if temperature <= COLD else _FRESH if temperature >= HOT else ("main",)
    rows = db.execute(
        select(Recipe.slug, RecipeVersion)
        .join(RecipeVersion, RecipeVersion.id == Recipe.published_version_id)
        .where(is_public(), RecipeVersion.countries.any(Country.code == code))
        # The same weather gives the same dishes, whatever their age.
        .order_by(case((RecipeVersion.course.in_(wanted), 0), else_=1), func.md5(Recipe.slug))
        .limit(DISHES)
        .options(selectinload(RecipeVersion.countries), selectinload(RecipeVersion.photo))
    )
    return [summarize(slug, version) for slug, version in rows]
