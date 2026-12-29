"""F10: what can be cooked with what is in the kitchen."""

from typing import Any

import pytest

from app.modules.catalog import matching
from app.modules.catalog.publication import retract
from tests.features.browser import Browser
from tests.features.catalog.recipes import AddRecipe
from tests.features.people import Join


def _lines(*names: str) -> list[dict[str, Any]]:
    return [{"name": name} for name in names]


@pytest.fixture(autouse=True)
def cookbook(add_recipe: AddRecipe) -> None:
    add_recipe(title="Eggs and bacon", ingredients=_lines("eggs", "smoked bacon", "salt"))
    add_recipe(
        title="Carbonara", ingredients=_lines("spaghetti", "guanciale", "egg yolks", "pecorino")
    )
    add_recipe(title="Moussaka", ingredients=_lines("eggplants", "ground lamb", "milk", "flour"))
    add_recipe(
        title="Curry",
        ingredients=_lines("chickpeas", "coconut milk", "curry paste"),
        prep_minutes=5,
        cook_minutes=15,
        total_minutes=20,
    )


def _titles(answer: Any) -> list[str]:  # noqa: ANN401
    return [item["recipe"]["title"] for item in answer.json()["items"]]


def test_the_closest_recipe_comes_first_and_says_what_is_missing(browser: Browser) -> None:
    answer = browser.get("/matches", params={"have": ["2 eggs", "bacon"]})

    assert _titles(answer) == ["Eggs and bacon", "Carbonara"]
    first, second = answer.json()["items"]
    assert (first["have"], first["missing"], first["staples"]) == (
        ["eggs", "smoked bacon"],
        [],
        ["salt"],
    )
    assert second["missing"] == ["spaghetti", "pecorino"]


def test_the_best_recipe_is_found_behind_many_newer_ones(
    browser: Browser, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Carbonara is newer than Eggs and bacon, and shares a food too.
    monkeypatch.setattr(matching, "CANDIDATES", 1)

    answer = browser.get("/matches", params={"have": ["eggs", "bacon"]})

    assert _titles(answer) == ["Eggs and bacon"]


def test_one_address_cannot_ask_without_end(browser: Browser) -> None:
    codes = [browser.get("/matches", params={"have": "eggs"}).status_code for _ in range(61)]

    assert codes == [200] * 60 + [429]


def test_other_names_of_a_food_are_known(browser: Browser) -> None:
    assert _titles(browser.get("/matches", params={"have": "aubergine"})) == ["Moussaka"]


def test_coconut_milk_is_not_milk(browser: Browser) -> None:
    answer = browser.get("/matches", params={"have": "milk", "without_group": "nuts"})
    assert _titles(answer) == ["Moussaka"]

    curry = browser.get("/matches", params={"have": "chickpeas", "without_group": "milk"})

    assert _titles(curry) == ["Curry"]
    assert curry.json()["items"][0]["unchecked"] == ["curry paste"]


@pytest.mark.parametrize(
    ("leave_out", "kept"),
    [
        ({"without_group": "pork"}, ["Moussaka"]),
        ({"without_group": "eggs"}, ["Moussaka"]),
        ({"without": "Bacon"}, ["Moussaka"]),
        ({"without": "yolk"}, ["Moussaka"]),
        ({"without": "salt"}, ["Moussaka", "Carbonara"]),
    ],
)
def test_what_is_left_out_never_comes_back(
    browser: Browser, leave_out: dict[str, str], kept: list[str]
) -> None:
    answer = browser.get("/matches", params={"have": ["eggs", "eggplant"]} | leave_out)

    assert _titles(answer) == kept


def test_what_a_person_saved_always_applies(join: Join) -> None:
    ada = join()
    ada.patch("/me/preferences", {"excluded_groups": ["pork"], "excluded_foods": ["lamb"]})

    answer = ada.get("/matches", params={"have": ["eggs", "eggplant"]})

    assert _titles(answer) == []
    assert answer.json()["left_out_groups"] == ["pork"]
    assert answer.json()["left_out_foods"] == ["lamb"]


def test_the_time_limit_leaves_out_what_is_longer(browser: Browser) -> None:
    params = {"have": ["chickpeas", "eggs"], "max_time": 30}

    assert _titles(browser.get("/matches", params=params)) == ["Curry"]


def test_an_unknown_ingredient_is_said_to_be_unknown(browser: Browser) -> None:
    answer = browser.get("/matches", params={"have": ["unobtainium", "eggs"]}).json()

    assert answer["unknown"] == ["unobtainium"]
    assert len(answer["items"]) == 2


def test_a_hidden_recipe_is_never_offered(
    browser: Browser,
    add_recipe: AddRecipe,
    db: Any,  # noqa: ANN401
) -> None:
    recipe = add_recipe(title="Secret", ingredients=_lines("durian"))
    assert _titles(browser.get("/matches", params={"have": "durian"})) == ["Secret"]

    retract(db, db.merge(recipe))
    db.commit()

    assert _titles(browser.get("/matches", params={"have": "durian"})) == []


def test_a_request_without_ingredients_is_refused(browser: Browser) -> None:
    assert browser.get("/matches").status_code == 422
    assert browser.get("/matches", params={"have": ""}).status_code == 422


def test_the_recipe_page_tells_what_is_in_the_dish(browser: Browser) -> None:
    curry = browser.get("/recipes/curry").json()
    moussaka = browser.get("/recipes/moussaka").json()

    assert (curry["contains"], curry["unchecked"]) == ([], ["curry paste"])
    assert (moussaka["contains"], moussaka["unchecked"]) == (["gluten", "meat", "milk"], [])
