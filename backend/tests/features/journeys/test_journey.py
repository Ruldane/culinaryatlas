"""F41: around the world in 80 dinners."""

from datetime import date, timedelta
from typing import Any

import pytest

from tests.features.browser import Browser, error_code
from tests.features.catalog.recipes import AddRecipe
from tests.features.journal.test_journal import TODAY, cook
from tests.features.paper import watch_pages
from tests.features.people import Join

PATH = "/me/journey"


@pytest.fixture
def atlas(add_recipe: AddRecipe) -> None:
    add_recipe()
    add_recipe(title="Pot-au-feu", countries=["FR"], terms=[])
    add_recipe(title="Miso soup", countries=["JP"], terms=[])


def leave(person: Browser, day: date = TODAY) -> Any:  # noqa: ANN401
    response = person.post(PATH, {"started_on": str(day)})
    assert response.status_code == 201, response.text
    return response.json()["journey"]


@pytest.mark.usefixtures("atlas")
def test_a_journey_goes_from_neighbor_to_neighbor(join: Join) -> None:
    ada = join()
    before = ada.get(PATH).json()

    journey = leave(ada)

    assert before == {"journey": None, "ready": 3}
    assert [stop["code"] for stop in journey["stops"]] == ["FR", "JP", "MA"]
    assert (journey["cooked"], journey["next"]["code"]) == (0, "FR")
    assert [recipe["slug"] for recipe in journey["recipes"]] == ["pot-au-feu"]


@pytest.mark.usefixtures("atlas")
def test_what_the_journal_says_moves_the_journey(join: Join) -> None:
    ada = join()
    cook(ada, "pot-au-feu", cooked_on=str(TODAY - timedelta(days=3)))
    leave(ada)
    cook(ada, "miso-soup")

    journey = ada.get(PATH).json()["journey"]

    # A dinner before the departure does not count, and the order is free.
    assert [stop["dinner"] is not None for stop in journey["stops"]] == [False, True, False]
    assert journey["stops"][1]["dinner"] == {"title": "Miso soup", "cooked_on": str(TODAY)}


@pytest.mark.usefixtures("atlas")
def test_the_last_dinner_brings_home(join: Join) -> None:
    ada = join()
    leave(ada)
    for slug in ("pot-au-feu", "miso-soup"):
        ada.post(f"{PATH}/dinners", {"slug": slug, "cooked_on": str(TODAY)})

    last = {"slug": "chicken-tagine", "cooked_on": str(TODAY), "rating": 5, "note": "Home!"}
    journey = ada.post(f"{PATH}/dinners", last).json()["journey"]

    assert (journey["cooked"], journey["finished_on"], journey["next"]) == (3, str(TODAY), None)
    assert ada.get("/me/journal").json()["items"][0]["note"] == "Home!"


def test_a_dinner_outside_the_road_is_refused(join: Join, add_recipe: AddRecipe) -> None:
    add_recipe()
    ada = join()
    leave(ada)
    add_recipe(title="Miso soup", countries=["JP"], terms=[])
    yesterday = str(TODAY - timedelta(days=1))

    elsewhere = ada.post(f"{PATH}/dinners", {"slug": "miso-soup", "cooked_on": str(TODAY)})
    early = ada.post(f"{PATH}/dinners", {"slug": "chicken-tagine", "cooked_on": yesterday})

    assert (elsewhere.status_code, error_code(elsewhere)) == (409, "not_on_the_road")
    assert early.status_code == 422


@pytest.mark.usefixtures("atlas")
def test_one_journey_at_a_time_and_each_their_own(join: Join) -> None:
    ada, eve = join("ada"), join("eve")
    leave(ada)

    again = ada.post(PATH, {"started_on": str(TODAY)})
    late = eve.post(PATH, {"started_on": str(TODAY - timedelta(days=9))})

    assert (again.status_code, error_code(again)) == (409, "journey_running")
    assert late.status_code == 422
    assert eve.get(PATH).json()["journey"] is None
    assert eve.delete(PATH).status_code == 404
    assert ada.delete(PATH).status_code == 204
    assert ada.get(PATH).json()["journey"] is None


def test_an_empty_atlas_has_no_road(join: Join) -> None:
    refused = join().post(PATH, {"started_on": str(TODAY)})

    assert (refused.status_code, error_code(refused)) == (409, "no_road")


@pytest.mark.usefixtures("atlas")
def test_what_the_person_leaves_out_is_not_proposed(join: Join) -> None:
    ada = join()
    ada.patch("/me/preferences", {"excluded_foods": ["chicken"]})

    assert leave(ada)["recipes"] == []


@pytest.mark.usefixtures("atlas")
def test_the_notebook_is_printed_at_any_point(join: Join, monkeypatch: pytest.MonkeyPatch) -> None:
    ada = join()
    assert ada.post(f"{PATH}/notebook", {}).status_code == 404
    leave(ada)
    dinner = {"slug": "pot-au-feu", "cooked_on": str(TODAY), "rating": 4, "note": "Très bon."}
    ada.post(f"{PATH}/dinners", dinner)

    asked = {"language": "fr", "names": {"JP": "Japon", "FR": "France", "MA": "Maroc"}}
    pages = watch_pages(monkeypatch)
    response = ada.post(f"{PATH}/notebook", asked)

    assert response.headers["content-type"] == "application/pdf"
    assert response.content.startswith(b"%PDF-")
    cover, dinners, left, _ = pages
    assert "Le tour du monde" in " ".join(cover)
    assert "Pot-au-feu" in dinners
    assert "Très bon." in dinners
    assert "2. Japon" in left
    assert "3. Maroc" in left
