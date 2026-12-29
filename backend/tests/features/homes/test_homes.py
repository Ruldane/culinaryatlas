"""F48: several people, one pantry, the same lists and the same week."""

from typing import Any

import pytest
from sqlalchemy import text
from sqlalchemy.orm import Session

from tests.features.accounts.test_api_tokens import FILL, HOUSEHOLD, READ, call, create
from tests.features.browser import Browser, error_code
from tests.features.catalog.recipes import AddRecipe
from tests.features.people import Join

HOME = "/me/home"
PANTRY = "/me/pantry/items"
LISTS = "/me/shopping-lists"
WEEK = "/me/meal-plan?start=2027-01-04&end=2027-01-10"


def held(secret: str) -> dict[str, str]:
    return {"X-Link-Secret": secret}


def invite(person: Browser) -> str:
    response = person.post(f"{HOME}/link")
    assert response.status_code == 200, response.text
    return str(response.json()["secret"])


def move_in(host: Browser, *others: Browser) -> None:
    """Start a home, unless the host has one, and let the others in."""
    if host.get(HOME).json()["home"] is None:
        assert host.post(HOME, {"name": "Rue des Lilas"}).status_code == 201
    for other in others:
        joined = other.post("/homes/held/join", headers=held(invite(host)))
        assert joined.status_code == 200, joined.text


def names(person: Browser) -> list[str]:
    return [item["name"] for item in person.get(PANTRY).json()["items"]]


def test_an_invitation_says_who_is_there_before_anyone_joins(join: Join) -> None:
    ada, bob = join(), join("bob")
    assert ada.get(HOME).json() == {"home": None}
    assert ada.post(HOME, {"name": " Rue des Lilas "}).status_code == 201
    secret = invite(ada)

    door = bob.get("/homes/held", headers=held(secret)).json()
    assert door == {"name": "Rue des Lilas", "members": ["Ada"]}
    # Looking at the door opens nothing.
    assert bob.get(HOME).json() == {"home": None}

    home = bob.post("/homes/held/join", headers=held(secret)).json()["home"]
    assert [(one["handle"], one["you"]) for one in home["members"]] == [
        ("ada", False),
        ("bob", True),
    ]
    assert ada.get("/me/notifications").json()["items"][0]["kind"] == "home"


def test_a_link_opens_once_and_not_for_ever(join: Join, db: Session) -> None:
    ada, bob, eve = join(), join("bob"), join("eve")
    move_in(ada)
    secret = invite(ada)
    assert bob.post("/homes/held/join", headers=held(secret)).status_code == 200
    assert error_code(eve.post("/homes/held/join", headers=held(secret))) == "not_found"

    late = invite(ada)
    db.execute(text("UPDATE homes SET link_until = now() - interval '1 second'"))
    db.commit()
    assert eve.get("/homes/held", headers=held(late)).status_code == 404

    stopped = invite(ada)
    assert ada.delete(f"{HOME}/link").status_code == 204
    assert eve.get("/homes/held", headers=held(stopped)).status_code == 404


def test_the_pantry_is_one(join: Join) -> None:
    ada, bob, eve = join(), join("bob"), join("eve")
    ada.post(PANTRY, {"items": [{"name": "eggs", "quantity": 6}, {"name": "rice"}]})
    bob.post(PANTRY, {"items": [{"name": "butter"}]})
    move_in(ada, bob)

    assert names(ada) == names(bob) == ["butter", "eggs", "rice"]
    # The same thing grows, whoever brings it.
    bob.post(PANTRY, {"items": [{"name": "egg", "quantity": 4}]})
    (eggs,) = [one for one in ada.get(PANTRY).json()["items"] if one["name"] == "eggs"]
    assert eggs["quantity"] == "10"
    assert bob.patch(f"{PANTRY}/{eggs['id']}", {"quantity": 9}).status_code == 200
    assert bob.delete(f"{PANTRY}/{eggs['id']}").status_code == 204
    assert names(ada) == ["butter", "rice"]
    assert names(eve) == []


def test_a_line_ticked_by_one_is_ticked_for_all(join: Join) -> None:
    ada, bob, eve = join(), join("bob"), join("eve")
    move_in(ada, bob)
    path = f"{LISTS}/{ada.post(LISTS, {'name': 'Friday'}).json()['id']}"
    milk = f"{path}/items/{ada.post(f'{path}/items', {'name': 'milk'}).json()['id']}"

    assert [one["name"] for one in bob.get(LISTS).json()["items"]] == ["Friday"]
    assert bob.patch(milk, {"bought": True}).status_code == 200
    assert ada.get(path).json()["items"][0]["bought"] is True
    assert eve.get(path).status_code == eve.patch(milk, {"bought": False}).status_code == 404
    # What was bought goes to the pantry of all.
    assert bob.post(f"{path}/put-away").json()["items"] == []
    assert names(ada) == names(bob) == ["milk"]


def test_the_week_is_one_and_is_bought_once(join: Join, add_recipe: AddRecipe) -> None:
    add_recipe(title="Pancakes", servings=2, ingredients=[{"name": "flour", "quantity": "200"}])
    ada, bob = join(), join("bob")
    move_in(ada, bob)
    meal = {"slug": "pancakes", "day": "2027-01-05", "slot": "dinner", "servings": 2}
    planned = ada.post("/me/meal-plan/entries", meal).json()["id"]
    bob.post("/me/meal-plan/entries", meal | {"day": "2027-01-06"})

    assert ada.get(WEEK).json() == bob.get(WEEK).json()
    period = {"start": "2027-01-04", "end": "2027-01-10"}
    bought = bob.post(f"{LISTS}/from-plan", period).json()
    assert [(one["name"], one["quantity"]) for one in bought["items"]] == [("flour", "400")]
    moved = bob.patch(f"/me/meal-plan/entries/{planned}", {"servings": 4})
    assert moved.json()["servings"] == 4


def test_what_is_personal_stays_personal(join: Join, add_recipe: AddRecipe) -> None:
    add_recipe(title="Pancakes")
    ada, bob = join(), join("bob")
    move_in(ada, bob)
    ada.patch("/me/preferences", {"excluded_groups": ["peanuts"]})
    ada.post("/me/journal", {"slug": "pancakes", "cooked_on": "2026-01-05"})
    ada.put("/me/favorites/pancakes")

    assert bob.get("/me/preferences").json()["excluded_groups"] == []
    assert bob.get("/me/journal").json()["items"] == []
    assert bob.get("/me/favorites").json()["items"] == []


def test_who_leaves_takes_what_they_wrote(join: Join, scalar: Any) -> None:  # noqa: ANN401
    ada, bob = join(), join("bob")
    ada.post(PANTRY, {"items": [{"name": "rice"}]})
    bob.post(PANTRY, {"items": [{"name": "butter"}]})
    move_in(ada, bob)

    assert ada.delete(HOME).status_code == 204
    assert (names(ada), names(bob)) == (["rice"], ["butter"])
    assert [one["handle"] for one in bob.get(HOME).json()["home"]["members"]] == ["bob"]
    assert bob.delete(HOME).status_code == 204
    assert scalar("SELECT count(*) FROM homes") == 0


def test_only_the_first_of_the_home_takes_someone_out(join: Join) -> None:
    ada, bob, eve = join(), join("bob"), join("eve")
    move_in(ada, bob, eve)

    assert error_code(bob.delete(f"{HOME}/members/eve")) == "first_only"
    assert ada.delete(f"{HOME}/members/eve").status_code == 204
    assert eve.get(HOME).json() == {"home": None}
    # The next one in line takes the place of the first.
    ada.delete(HOME)
    move_in(bob, eve)
    assert bob.delete(f"{HOME}/members/eve").status_code == 204


def test_one_person_has_one_home(join: Join) -> None:
    ada, bob = join(), join("bob")
    move_in(ada)
    move_in(bob)

    assert error_code(ada.post(HOME, {"name": "Another"})) == "already_home"
    refused = bob.post("/homes/held/join", headers=held(invite(ada)))
    assert error_code(refused) == "already_home"


def test_a_home_has_eight_places(join: Join) -> None:
    ada = join()
    move_in(ada, *(join(f"mate{number}") for number in range(7)))
    secret = invite(ada)

    late = join("late")
    assert error_code(late.post("/homes/held/join", headers=held(secret))) == "home_full"


@pytest.mark.parametrize("path", [f"{HOME}/link", f"{HOME}/members/bob", HOME])
def test_nothing_works_without_a_home(join: Join, path: str) -> None:
    assert error_code(join().delete(path)) == "not_found"


def test_a_program_reads_the_home_and_changes_nothing_of_it(join: Join, browser: Browser) -> None:
    ada, bob = join(), join("bob")
    move_in(ada, bob)
    token = create(ada, HOUSEHOLD)

    seen = call(browser, token, HOME).json()["home"]
    assert [one["display_name"] for one in seen["members"]] == ["Ada", "Bob"]
    writer = create(ada, FILL)
    for path, body in ((f"{HOME}/link", {"ask": 1}), (HOME, {"name": "Another"})):
        assert call(browser, writer, path, body).status_code == 401
    assert call(browser, create(ada, READ), HOME).status_code == 403


def test_a_home_leaves_with_its_last_account(join: Join, scalar: Any) -> None:  # noqa: ANN401
    ada, bob = join(), join("bob")
    move_in(ada, bob)
    ada.post(PANTRY, {"items": [{"name": "rice"}]})

    copy = ada.get("/me/export").json()
    assert copy["home"] == [{"name": "Rue des Lilas", "joined_at": copy["home"][0]["joined_at"]}]
    ada.post("/me/delete", {"password": "correct horse battery"})

    assert [one["handle"] for one in bob.get(HOME).json()["home"]["members"]] == ["bob"]
