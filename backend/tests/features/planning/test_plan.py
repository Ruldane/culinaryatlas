"""F19: the meals of the week, and what to buy for them."""

from typing import Any

import pytest

from app.modules.catalog.publication import retract
from tests.features.browser import Browser, error_code
from tests.features.catalog.recipes import AddRecipe
from tests.features.people import Join

PLAN = "/me/meal-plan"
LISTS = "/me/shopping-lists"
WEEK = {"start": "2027-01-04", "end": "2027-01-10"}
Lines = list[dict[str, Any]]


@pytest.fixture(autouse=True)
def cookbook(add_recipe: AddRecipe) -> None:
    add_recipe(
        title="Pancakes",
        servings=2,
        ingredients=[
            {"name": "flour", "quantity": "200", "unit": "g"},
            {"name": "eggs", "quantity": "3"},
            {"name": "butter", "quantity": "2", "unit": "tbsp"},
            {"name": "salt"},
        ],
    )
    add_recipe(
        title="Bread",
        servings=None,
        ingredients=[
            {"name": "Flour", "quantity": "0.5", "quantity_max": "0.6", "unit": "kg"},
            {"name": "butter", "quantity": "50", "unit": "g"},
            {"name": "water", "quantity": "300", "unit": "ml"},
            {"name": "sesame seeds"},
        ],
    )


def _plan(person: Browser, slug: str, day: str = "2027-01-05", **values: Any) -> dict[str, Any]:  # noqa: ANN401
    body = {"slug": slug, "day": day, "slot": "dinner"} | values
    response = person.post(f"{PLAN}/entries", body)
    assert response.status_code == 201, response.text
    entry: dict[str, Any] = response.json()
    return entry


def _lines(shopping: dict[str, Any], at_home: str | None = None) -> Lines:
    return [
        {"name": item["name"], "quantity": item["quantity"], "unit": item["unit"]}
        for item in shopping["items"]
        if item["at_home"] == at_home
    ]


def test_meals_are_planned_moved_and_removed(join: Join) -> None:
    ada = join()
    ada.patch("/me/preferences", {"household_size": 5})
    late = _plan(ada, "pancakes", day="2027-01-06", slot="breakfast", servings=4)
    early = _plan(ada, "pancakes")
    unknown = _plan(ada, "bread")
    _plan(ada, "bread", day="2027-02-01")

    assert (late["servings"], early["servings"], unknown["servings"]) == (4, 5, None)
    entries = ada.get(PLAN, params=WEEK).json()["items"]
    assert [entry["recipe"]["title"] for entry in entries] == ["Pancakes", "Bread", "Pancakes"]

    path = f"{PLAN}/entries/{late['id']}"
    moved = ada.patch(path, {"day": "2027-01-04", "slot": "lunch", "servings": 1}).json()
    assert (moved["day"], moved["slot"], moved["servings"]) == ("2027-01-04", "lunch", 1)
    assert ada.delete(path).status_code == 204
    assert len(ada.get(PLAN, params=WEEK).json()["items"]) == 2


def test_a_plan_is_private(join: Join, browser: Browser) -> None:
    entry = _plan(join("ada"), "pancakes")
    bob = join("bob")

    assert bob.get(PLAN, params=WEEK).json() == {"items": []}
    assert bob.patch(f"{PLAN}/entries/{entry['id']}", {"servings": 1}).status_code == 404
    assert bob.delete(f"{PLAN}/entries/{entry['id']}").status_code == 404
    assert browser.get(PLAN, params=WEEK).status_code == 401


@pytest.mark.parametrize(
    "change", [{"servings": 0}, {"servings": 101}, {"slot": "midnight"}, {"day": "someday"}]
)
def test_wrong_meals_are_refused(join: Join, change: dict[str, Any]) -> None:
    body = {"slug": "pancakes", "day": "2027-01-05", "slot": "dinner"} | change

    assert join().post(f"{PLAN}/entries", body).status_code == 422


def test_a_period_has_limits(join: Join) -> None:
    ada = join()

    assert ada.post(f"{PLAN}/entries", {"slug": "x", "day": "2027-01-05", "slot": "dinner"})
    for wrong in ({"start": "2027-01-10", "end": "2027-01-04"}, WEEK | {"end": "2027-04-01"}):
        assert ada.get(PLAN, params=wrong).status_code == 422
        assert ada.post(f"{LISTS}/from-plan", wrong).status_code == 422


def test_a_hidden_recipe_leaves_an_empty_place(
    join: Join,
    add_recipe: AddRecipe,
    db: Any,  # noqa: ANN401
) -> None:
    recipe = add_recipe(title="Gone")
    ada = join()
    _plan(ada, "gone")
    retract(db, db.merge(recipe))
    db.commit()

    [entry] = ada.get(PLAN, params=WEEK).json()["items"]

    assert entry["recipe"] is None
    assert ada.post(f"{LISTS}/from-plan", WEEK).status_code == 409


def test_the_list_adds_what_the_meals_ask_for(join: Join) -> None:
    ada = join()
    _plan(ada, "pancakes", servings=4)
    _plan(ada, "pancakes", day="2027-01-06", servings=1)
    _plan(ada, "bread")

    created = ada.post(f"{LISTS}/from-plan", WEEK)

    assert created.status_code == 201
    shopping = created.json()
    # 400 + 100 + 600 g, where the upper quantity of a range is the safe one.
    # Eggs are bought whole: 6 + 1.5. A spoon of butter is not a weight, so there are two lines.
    assert _lines(shopping) == [
        {"name": "flour", "quantity": "1.1", "unit": "kg"},
        {"name": "eggs", "quantity": "8", "unit": None},
        {"name": "butter", "quantity": "5", "unit": "tbsp"},
        {"name": "butter", "quantity": "50", "unit": "g"},
        {"name": "sesame seeds", "quantity": None, "unit": None},
    ]
    assert _lines(shopping, "staple") == [{"name": "salt", "quantity": None, "unit": None}]
    assert shopping["items"][0]["sources"] == ["Pancakes", "Bread"]


def test_what_is_in_the_pantry_is_not_bought_again(join: Join) -> None:
    ada = join()
    _plan(ada, "pancakes")
    pantry = [
        {"name": "Flour", "quantity": "50", "unit": "g"},
        {"name": "egg", "quantity": "12"},
        {"name": "butter"},
        {"name": "flour", "quantity": "5", "unit": "kg", "expires_on": "2020-01-01"},
    ]
    ada.post("/me/pantry/items", {"items": pantry})
    ada.patch("/me/preferences", {"household_size": None})

    shopping = ada.post(f"{LISTS}/from-plan", WEEK).json()

    assert _lines(shopping) == [{"name": "flour", "quantity": "150", "unit": "g"}]
    assert [line["name"] for line in _lines(shopping, "pantry")] == ["eggs", "butter"]
    bought_again = ada.post(f"{LISTS}/from-plan", WEEK | {"use_pantry": False}).json()
    assert len(_lines(bought_again)) == 3


def test_a_list_is_corrected_by_hand(join: Join) -> None:
    ada = join()
    created = ada.post(LISTS, {"name": "Saturday market"})
    path = f"{LISTS}/{created.json()['id']}"
    soap = ada.post(f"{path}/items", {"name": "Soap"}).json()
    figs = ada.post(f"{path}/items", {"name": "Figs", "quantity": "6"}).json()

    ada.patch(f"{path}/items/{figs['id']}", {"quantity": "500", "unit": "g", "bought": True})
    ada.patch(path, {"name": "Sunday market"})

    shopping = ada.get(path).json()
    assert shopping["name"] == "Sunday market"
    assert [(item["name"], item["quantity"], item["bought"]) for item in shopping["items"]] == [
        ("Soap", None, False),
        ("Figs", "500", True),
    ]
    assert ada.delete(f"{path}/items/{soap['id']}").status_code == 204
    [summary] = ada.get(LISTS).json()["items"]
    assert (summary["left"], summary["bought"]) == (0, 1)
    assert ada.delete(path).status_code == 204
    assert ada.get(path).status_code == 404


def test_what_was_bought_goes_to_the_pantry(join: Join) -> None:
    ada = join()
    path = f"{LISTS}/{ada.post(LISTS, {'name': 'Market'}).json()['id']}"
    figs = ada.post(f"{path}/items", {"name": "Figs", "quantity": "6"}).json()
    ada.post(f"{path}/items", {"name": "Soap"})
    ada.patch(f"{path}/items/{figs['id']}", {"bought": True})

    shopping = ada.post(f"{path}/put-away").json()

    assert [item["name"] for item in shopping["items"]] == ["Soap"]
    [item] = ada.get("/me/pantry/items").json()["items"]
    assert (item["name"], item["quantity"]) == ("Figs", "6")
    # A second press finds nothing more to put away.
    ada.post(f"{path}/put-away")
    assert ada.get("/me/pantry/items").json()["items"][0]["quantity"] == "6"


def test_lists_are_private(join: Join, browser: Browser) -> None:
    ada, bob = join("ada"), join("bob")
    path = f"{LISTS}/{ada.post(LISTS, {'name': 'Mine'}).json()['id']}"
    item = f"{path}/items/{ada.post(f'{path}/items', {'name': 'Figs'}).json()['id']}"
    other = f"{LISTS}/{bob.post(LISTS, {'name': 'His'}).json()['id']}"

    assert [one["name"] for one in bob.get(LISTS).json()["items"]] == ["His"]
    answers = [
        bob.get(path),
        bob.patch(path, {"name": "Stolen"}),
        bob.delete(path),
        bob.post(f"{path}/items", {"name": "Poison"}),
        bob.post(f"{path}/put-away"),
        bob.patch(item, {"bought": True}),
        # The list is his, but not the item.
        bob.delete(item.replace(path, other)),
    ]
    assert {answer.status_code for answer in answers} == {404}
    assert browser.get(LISTS).status_code == 401


def test_an_empty_plan_makes_no_list(join: Join) -> None:
    refused = join().post(f"{LISTS}/from-plan", WEEK)

    assert (refused.status_code, error_code(refused)) == (409, "nothing_planned")
