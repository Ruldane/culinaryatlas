"""F44: a restaurant for one evening."""

from datetime import UTC, datetime, timedelta
from typing import Any

import pytest
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.sitewide.privacy.retention import forget_old
from tests.features.browser import Browser, error_code
from tests.features.catalog.recipes import AddRecipe
from tests.features.community.conftest import kinds
from tests.features.paper import watch_pages
from tests.features.people import Join

MINE = "/me/restaurants"
HELD = "/restaurants/held"


@pytest.fixture(autouse=True)
def dishes(add_recipe: AddRecipe) -> None:
    add_recipe()
    add_recipe(title="Harira")


def open_one(person: Browser, **changes: Any) -> Any:  # noqa: ANN401
    evening = datetime.now(UTC) + timedelta(days=5)
    body = {
        "name": "Chez Ada",
        "opens_at": evening.isoformat(),
        "seats": 4,
        "coin": "songs",
        "dishes": [{"slug": "harira", "price": 2}, {"slug": "chicken-tagine", "price": 5}],
    }
    return person.post(MINE, body | changes)


def book(browser: Browser, secret: str, **changes: Any) -> Any:  # noqa: ANN401
    body = {"name": "Rose", "guests": 2} | changes
    return browser.post(f"{HELD}/bookings", body, headers={"X-Link-Secret": secret})


def test_a_guest_reads_the_menu_and_books_without_an_account(join: Join, browser: Browser) -> None:
    ada = join()
    made = open_one(ada).json()

    menu = browser.get(HELD, headers={"X-Link-Secret": made["secret"]}).json()
    booked = book(browser, made["secret"], avoids="Peanuts")

    assert (menu["name"], menu["host"], menu["seats_left"]) == ("Chez Ada", "Ada", 4)
    assert [line["recipe"]["slug"] for line in menu["dishes"]] == ["harira", "chicken-tagine"]
    assert booked.status_code == 201, booked.text
    # A guest never reads who else comes, nor what they avoid.
    assert booked.json()["seats_left"] == 2
    assert "bookings" not in booked.json()
    (mine,) = ada.get(MINE).json()["items"]
    assert (mine["bookings"][0]["name"], mine["bookings"][0]["avoids"]) == ("Rose", "Peanuts")
    assert kinds(ada) == ["booking"]


def test_a_full_restaurant_takes_nobody_else(join: Join, browser: Browser) -> None:
    ada = join()
    made = open_one(ada, seats=3).json()
    book(browser, made["secret"])

    full = book(browser, made["secret"])
    booking = ada.get(MINE).json()["items"][0]["bookings"][0]["id"]
    ada.delete(f"{MINE}/{made['supper']['id']}/bookings/{booking}")

    assert (full.status_code, error_code(full)) == (409, "restaurant_full")
    assert book(browser, made["secret"], guests=3).status_code == 201


def test_the_evening_closes_the_bookings(join: Join, browser: Browser, db: Session) -> None:
    secret = open_one(join()).json()["secret"]
    db.execute(text("UPDATE suppers SET opens_at = now() - interval '1 minute'"))
    db.commit()

    late = book(browser, secret)

    assert (late.status_code, error_code(late)) == (409, "kitchen_closed")
    assert not browser.get(HELD, headers={"X-Link-Secret": secret}).json()["can_book"]


def test_a_new_link_stops_the_old_one(join: Join, browser: Browser) -> None:
    ada = join()
    made = open_one(ada).json()
    book(browser, made["secret"])

    renewed = ada.post(f"{MINE}/{made['supper']['id']}/link").json()

    assert book(browser, made["secret"]).status_code == 404
    assert len(renewed["supper"]["bookings"]) == 1
    assert book(browser, renewed["secret"]).status_code == 201


def test_nobody_else_touches_a_restaurant(join: Join) -> None:
    ada, eve = join("ada"), join("eve")
    path = f"{MINE}/{open_one(ada).json()['supper']['id']}"

    assert eve.delete(path).status_code == 404
    assert eve.post(f"{path}/menu", {}).status_code == 404
    assert eve.post(f"{path}/bills", {}).status_code == 404
    assert eve.get(MINE).json()["items"] == []
    assert ada.delete(path).status_code == 204


def test_the_menu_and_the_bills_are_printed(
    join: Join, browser: Browser, monkeypatch: pytest.MonkeyPatch
) -> None:
    ada = join()
    made = open_one(ada).json()
    book(browser, made["secret"])
    book(browser, made["secret"], name="Léo", guests=1)
    path = f"{MINE}/{made['supper']['id']}"

    pages = watch_pages(monkeypatch)
    menu = ada.post(f"{path}/menu", {"language": "fr", "timezone": "Europe/Paris"})
    bills = ada.post(f"{path}/bills", {"language": "en"})

    assert menu.content.startswith(b"%PDF-")
    assert bills.headers["content-type"] == "application/pdf"
    printed, first, second, _ = pages
    assert {"Chez Ada", "2 chansons"} <= set(printed)
    assert {"Table of Rose", "14 songs"} <= set(first)
    assert "This bill is a game. It asks for no money." in second


def test_a_dish_that_leaves_the_site_leaves_the_menu(
    join: Join, browser: Browser, db: Session
) -> None:
    secret = open_one(join()).json()["secret"]
    db.execute(text("UPDATE recipes SET retracted_at = now() WHERE slug = 'harira'"))
    db.commit()

    menu = browser.get(HELD, headers={"X-Link-Secret": secret}).json()

    assert [line["recipe"]["slug"] for line in menu["dishes"]] == ["chicken-tagine"]


@pytest.mark.parametrize(
    "changes",
    [
        {"opens_at": "2020-01-01T19:00:00Z"},
        {"name": "https://evil.example"},
        {"dishes": []},
        {"coin": "euros"},
    ],
)
def test_a_restaurant_that_makes_no_sense_is_refused(join: Join, changes: dict[str, Any]) -> None:
    assert open_one(join(), **changes).status_code == 422


def test_an_old_evening_is_forgotten_with_its_guests(
    join: Join, browser: Browser, db: Session
) -> None:
    book(browser, open_one(join()).json()["secret"])
    db.execute(text("UPDATE suppers SET opens_at = now() - interval '31 days'"))

    forget_old(db)

    assert db.scalar(text("SELECT count(*) FROM supper_bookings")) == 0
