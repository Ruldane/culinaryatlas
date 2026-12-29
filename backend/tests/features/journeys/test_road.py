"""F41: the road around the world."""

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.modules.journeys.route import DINNERS, IDEAL, ROAD, plan_road


def test_the_road_passes_each_country_once(db: Session) -> None:
    known = set(db.scalars(text("SELECT code FROM countries")))

    assert len(ROAD) == len(set(ROAD))
    assert len(IDEAL) == DINNERS
    assert set(ROAD) <= known


def test_a_full_atlas_gives_the_ideal_journey() -> None:
    road = plan_road(set(ROAD))

    assert set(road) == IDEAL
    assert road == [code for code in ROAD if code in IDEAL]


def test_neighbors_fill_the_empty_places() -> None:
    without_france = plan_road(set(ROAD) - {"FR"})

    assert len(without_france) == DINNERS
    assert without_france[0] == "BE"
    assert plan_road({"JP", "FR", "BE"}) == ["FR", "BE", "JP"]
