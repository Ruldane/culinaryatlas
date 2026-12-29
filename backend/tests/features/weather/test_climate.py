"""F43: the table of the climates."""

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.modules.weather.climate import find_same_sky, load_climate


def names(*found: tuple[str, object]) -> list[str]:
    return [code for code, _ in found]


def test_the_table_is_whole_and_says_its_source(db: Session) -> None:
    climate = load_climate()
    known = set(db.scalars(text("SELECT code FROM countries")))

    assert set(climate.countries) <= known
    assert len(climate.countries) >= 200
    assert all(len(months) == 12 for months in climate.countries.values())
    assert "CRU TS" in climate.source
    assert climate.credit
    assert "odbl" in climate.license


def test_each_sky_finds_a_country_that_knows_it() -> None:
    world = {"NO", "GB", "MA", "SG", "EG"}

    assert names(*find_same_sky(-5, "snow", 1, world))[0] == "NO"
    assert names(*find_same_sky(5, "rain", 11, world))[0] == "GB"
    assert names(*find_same_sky(28, "rain", 1, world))[0] == "SG"
    assert names(*find_same_sky(29, "sun", 7, world))[0] in ("EG", "MA")


def test_snow_never_leads_to_the_tropics() -> None:
    found = names(*find_same_sky(0, "snow", 1, {"SG", "NO", "EG"}))

    assert found == ["NO", "EG", "SG"]
