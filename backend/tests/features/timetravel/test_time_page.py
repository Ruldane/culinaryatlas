"""F39: the time machine over the recipes of the atlas."""

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.modules.timetravel.history import find_arrival, region_of
from tests.features.browser import Browser
from tests.features.catalog.recipes import AddRecipe

ITALY = {
    "title": "Pomodoro",
    "countries": ["IT"],
    "terms": [],
    "ingredients": [{"name": "tomato"}, {"name": "garlic"}, {"name": "olive oil"}],
}
BREAD = ITALY | {"title": "Garlic bread", "ingredients": [{"name": "garlic"}, {"name": "flour"}]}


def test_the_map_learns_which_recipes_had_to_wait(browser: Browser, add_recipe: AddRecipe) -> None:
    add_recipe(**ITALY)
    add_recipe(**BREAD)
    tomato = find_arrival("tomato", "IT")
    assert tomato

    world = browser.get("/time").json()

    assert (world["first_year"], world["last_year"]) == (1000, 2000)
    assert world["countries"] == [{"code": "IT", "recipe_count": 2, "waits_until": [tomato.year]}]


def test_a_country_in_a_year(browser: Browser, add_recipe: AddRecipe) -> None:
    add_recipe(**ITALY)
    add_recipe(**BREAD)

    before = browser.get("/countries/IT/time?year=1400").json()
    today = browser.get("/countries/IT/time?year=2000").json()

    assert (before["recipe_count"], before["possible_count"]) == (2, 1)
    (missing,) = before["missing"]
    assert (missing["food"], missing["recipe_count"]) == ("tomato", 1)
    assert missing["source_url"].startswith("https://")
    assert [recipe["title"] for recipe in before["possible"]] == ["Garlic bread"]
    assert [recipe["title"] for recipe in before["impossible"]] == ["Pomodoro"]
    assert (today["possible_count"], today["missing"]) == (2, [])


def test_a_recipe_tells_where_its_foods_came_from(browser: Browser, add_recipe: AddRecipe) -> None:
    add_recipe(**ITALY)

    history = browser.get("/recipes/pomodoro/time").json()

    (italy,) = history["countries"]
    assert italy["country"]["code"] == "IT"
    assert [arrival["food"] for arrival in italy["arrivals"]] == ["tomato"]
    assert italy["possible_since"] == italy["arrivals"][0]["year"]


def test_what_no_source_says_is_said(browser: Browser, add_recipe: AddRecipe) -> None:
    add_recipe(**ITALY | {"ingredients": [{"name": "moon dust"}]})

    history = browser.get("/recipes/pomodoro/time").json()

    assert history["not_known"] == ["moon dust"]
    assert history["countries"][0]["possible_since"] is None


def test_every_country_of_the_atlas_is_in_a_region(db: Session) -> None:
    codes = db.scalars(text("SELECT code FROM countries")).all()

    assert [code for code in codes if region_of(code) is None] == []


def test_wrong_places_and_years_are_refused(browser: Browser, add_recipe: AddRecipe) -> None:
    add_recipe(**ITALY)

    assert browser.get("/countries/XX/time?year=1500").status_code == 404
    assert browser.get("/countries/IT/time?year=999").status_code == 422
    assert browser.get("/countries/IT/time").status_code == 422
    assert browser.get("/recipes/nothing/time").status_code == 404


def test_a_hidden_recipe_is_not_counted(browser: Browser, add_recipe: AddRecipe) -> None:
    add_recipe(published=False, **ITALY)

    assert browser.get("/time").json()["countries"] == []
