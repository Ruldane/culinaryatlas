"""F39: every date of the time machine has a source, and the file holds together."""

from app.modules.catalog.foods import read_foods
from app.modules.timetravel.history import find_arrival, load_history, region_of


def test_the_file_holds_together() -> None:
    history = load_history()
    places = [code for region in history.regions.values() for code in region.countries]
    used = {arrival.source for food in history.foods for arrival in food.arrivals}

    assert len(places) == len(set(places))
    assert used == set(history.sources)
    for food in history.foods:
        regions = [arrival.region for arrival in food.arrivals]
        assert read_foods(food.food).foods == (food.food,)
        assert len(regions) == len(set(regions))
        assert set(regions) | set(food.home) <= set(history.regions)
        assert not set(regions) & set(food.home)


def test_tomatoes_cross_the_ocean_one_way_and_wheat_the_other() -> None:
    tomato, wheat = find_arrival("tomato", "IT"), find_arrival("flour", "MX")

    assert tomato is not None
    assert tomato.year > 1492
    assert find_arrival("tomato", "MX") is None
    assert wheat is not None
    assert wheat.year > 1492
    assert find_arrival("flour", "IT") is None


def test_an_unknown_country_has_no_region() -> None:
    assert region_of("XX") is None
