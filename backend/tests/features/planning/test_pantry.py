"""F18: what is in the kitchen of one person."""

from datetime import UTC, datetime, timedelta
from typing import Any

import pytest

from tests.features.browser import Browser, error_code
from tests.features.catalog.recipes import AddRecipe
from tests.features.people import Join

ITEMS = "/me/pantry/items"
TODAY = datetime.now(UTC).date()


def _add(person: Browser, *items: dict[str, Any]) -> list[dict[str, Any]]:
    response = person.post(ITEMS, {"items": list(items)})
    assert response.status_code == 201, response.text
    found: list[dict[str, Any]] = person.get(ITEMS).json()["items"]
    return found


def test_items_are_added_changed_and_removed(join: Join) -> None:
    ada = join()
    assert ada.get(ITEMS).json() == {"items": []}

    late = str(TODAY + timedelta(days=30))
    soon = str(TODAY + timedelta(days=2))
    items = _add(
        ada,
        {"name": "Salt"},
        {"name": " Rice ", "quantity": "1.500", "unit": "kg", "expires_on": late},
        {"name": "Milk", "quantity": "1", "unit": "l", "expires_on": soon},
    )

    # What must be used first comes first.
    assert [item["name"] for item in items] == ["Milk", "Rice", "Salt"]
    rice = items[1]
    assert (rice["quantity"], rice["unit"], rice["expires_on"]) == ("1.5", "kg", late)

    path = f"{ITEMS}/{rice['id']}"
    changed = ada.patch(path, {"quantity": "800", "unit": "g", "expires_on": None}).json()
    assert (changed["quantity"], changed["unit"], changed["expires_on"]) == ("800", "g", None)
    assert ada.delete(path).status_code == 204
    assert len(ada.get(ITEMS).json()["items"]) == 2


def test_the_same_thing_twice_is_one_item(join: Join) -> None:
    ada = join()
    _add(ada, {"name": "Eggs", "quantity": "4"}, {"name": "egg", "quantity": "2"})
    items = _add(
        ada, {"name": "Eggs"}, {"name": "eggs", "quantity": "1", "expires_on": "2030-01-01"}
    )

    assert [(item["name"], item["quantity"]) for item in items] == [("eggs", "1"), ("Eggs", "6")]
    dated, plain = items
    refused = ada.patch(f"{ITEMS}/{dated['id']}", {"expires_on": None})
    assert (refused.status_code, error_code(refused)) == (409, "already_there")
    assert plain["id"] in {item["id"] for item in ada.get(ITEMS).json()["items"]}


@pytest.mark.parametrize(
    "item",
    [
        {"name": ""},
        {"name": "x" * 61},
        {"name": "Rice", "quantity": "0"},
        {"name": "Rice", "quantity": "-1"},
        {"name": "Rice", "unit": "kg"},
        {"name": "Rice", "quantity": "1", "unit": "stone"},
        {"name": "Rice", "expires_on": "soon"},
        {"name": "Rice", "user_id": "someone"},
    ],
)
def test_wrong_items_are_refused(join: Join, item: dict[str, Any]) -> None:
    assert join().post(ITEMS, {"items": [item]}).status_code == 422


def test_a_unit_cannot_stay_without_its_quantity(join: Join) -> None:
    ada = join()
    [rice] = _add(ada, {"name": "Rice", "quantity": "1", "unit": "kg"})

    assert ada.patch(f"{ITEMS}/{rice['id']}", {"quantity": None}).status_code == 422


def test_a_pantry_is_private(join: Join, browser: Browser) -> None:
    [milk] = _add(join("ada"), {"name": "Milk"})
    bob = join("bob")

    assert bob.get(ITEMS).json() == {"items": []}
    assert bob.patch(f"{ITEMS}/{milk['id']}", {"name": "Water"}).status_code == 404
    assert bob.delete(f"{ITEMS}/{milk['id']}").status_code == 404
    assert browser.get(ITEMS).status_code == 401
    assert browser.get("/me/pantry/matches").status_code == 401


def test_a_pantry_has_a_limit(join: Join) -> None:
    ada = join()
    for batch in range(4):
        _add(ada, *({"name": f"spice {batch * 50 + number}x"} for number in range(50)))

    refused = ada.post(ITEMS, {"items": [{"name": "one more"}]})

    assert (refused.status_code, error_code(refused)) == (409, "pantry_full")
    # Adding to what is there is still possible.
    assert ada.post(ITEMS, {"items": [{"name": "spice 3x"}]}).status_code == 201


def test_the_pantry_suggests_meals(join: Join, add_recipe: AddRecipe) -> None:
    add_recipe(title="Eggs and bacon", ingredients=[{"name": "eggs"}, {"name": "bacon"}])
    add_recipe(title="Rice pudding", ingredients=[{"name": "rice"}, {"name": "milk"}])
    ada = join()
    ada.patch("/me/preferences", {"excluded_groups": ["pork"]})
    past = str(TODAY - timedelta(days=3))
    _add(ada, {"name": "eggs"}, {"name": "rice"}, {"name": "milk", "expires_on": past})

    answer = ada.get("/me/pantry/matches").json()

    [pudding] = answer["items"]
    assert pudding["recipe"]["title"] == "Rice pudding"
    assert (pudding["have"], pudding["missing"]) == (["rice"], ["milk"])
    assert answer["past_date"] == ["milk"]
    assert answer["left_out_groups"] == ["pork"]
