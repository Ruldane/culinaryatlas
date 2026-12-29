"""F31 and F33: a table for everyone, and the cousins of a dish."""

from collections.abc import Callable
from typing import Any

import pytest

from tests.features.browser import Browser
from tests.features.catalog.recipes import AddRecipe


def _add(add_recipe: AddRecipe, title: str, country: str, *lines: str, **more: Any) -> None:  # noqa: ANN401
    ingredients = [{"name": line} for line in lines]
    add_recipe(title=title, countries=[country], terms=[], ingredients=ingredients, **more)


def _titles(dishes: list[dict[str, Any]]) -> list[str]:
    return [dish["recipe"]["title"] for dish in dishes]


def test_a_dish_suits_every_guest(browser: Browser, add_recipe: AddRecipe) -> None:
    _add(add_recipe, "Dal", "IN", "lentil", "onion", "garlic")
    _add(add_recipe, "Quiche", "FR", "egg", "cream", "flour")
    _add(add_recipe, "Aloo", "IN", "potato", "butter")

    answer = browser.post("/ideas/table", {"guests": [{"groups": ["milk"]}, {"foods": ["egg"]}]})

    assert answer.status_code == 200, answer.text
    table = answer.json()
    assert _titles(table["suits"]) == ["Dal"]
    # One ingredient is in the way of one guest: worth a word.
    assert _titles(table["almost"]) == ["Aloo"]
    assert table["almost"][0]["conflicts"] == [{"guest": 0, "lines": ["butter"]}]


def test_what_nobody_can_vouch_for_is_told(browser: Browser, add_recipe: AddRecipe) -> None:
    _add(add_recipe, "Soup", "FR", "leek", "vegetable stock")
    _add(add_recipe, "Salad", "FR", "leek", "potato")

    table = browser.post("/ideas/table", {"guests": [{"groups": ["celery"]}]}).json()

    assert _titles(table["suits"]) == ["Salad", "Soup"]
    assert table["suits"][1]["unchecked"] == ["vegetable stock"]


def test_the_guests_are_not_stored_and_time_counts(
    browser: Browser, add_recipe: AddRecipe, scalar: Callable[..., Any]
) -> None:
    _add(add_recipe, "Stew", "FR", "carrot", total_minutes=200)

    body = {"guests": [{"foods": ["egg"]}], "max_time": 30}

    assert browser.post("/ideas/table", body).json()["suits"] == []
    assert browser.post("/ideas/table", {"guests": []}).status_code == 422
    assert browser.post("/ideas/table", {"guests": [{"name": "Bob"}]}).status_code == 422
    assert scalar("SELECT count(*) FROM user_preferences") == 0


@pytest.fixture
def family(add_recipe: AddRecipe) -> None:
    _add(add_recipe, "Jollof", "SN", "rice", "tomato", "onion", "thyme", "salt")
    _add(add_recipe, "Paella", "ES", "rice", "tomato", "saffron", "salt")
    _add(add_recipe, "Arroz", "ES", "rice", "tomato", "onion", "garlic")
    _add(add_recipe, "Thieb", "SN", "rice", "tomato", "cod", "onion")
    _add(add_recipe, "Apple pie", "GB", "apple", "flour", "butter", "salt")


def test_cousins_live_elsewhere_and_share_foods(browser: Browser, family: None) -> None:
    cousins = browser.get("/recipes/jollof/cousins").json()["items"]

    # One for each country, never the same country, and salt makes no family.
    assert _titles(cousins) == ["Arroz"]
    assert set(cousins[0]["shared"]) == {"rice", "tomato", "onion"}


def test_a_hidden_recipe_has_no_cousins(browser: Browser, add_recipe: AddRecipe) -> None:
    add_recipe(published=False)
    assert browser.get("/recipes/chicken-tagine/cousins").status_code == 404
