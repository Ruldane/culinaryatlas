"""F50: what to do tonight for the meals of tomorrow."""

from datetime import UTC, datetime, timedelta
from typing import Any

import pytest
from sqlalchemy.orm import Session, sessionmaker

from app.modules.reminders.service import tell_people
from tests.features.accounts.test_api_tokens import HOUSEHOLD, READ, call, create
from tests.features.browser import Browser
from tests.features.catalog.recipes import AddRecipe
from tests.features.homes.test_homes import move_in
from tests.features.people import Join

ENTRIES = "/me/meal-plan/entries"
REMINDERS = "/me/reminders?today=2027-01-04"


@pytest.fixture(autouse=True)
def cookbook(add_recipe: AddRecipe) -> None:
    add_recipe(
        title="Hummus",
        ingredients=[{"name": "dried chickpeas", "quantity": "200", "unit": "g"}],
        steps=[
            {"instruction": "Rinse the chickpeas."},
            {"instruction": "Soak the chickpeas overnight in cold water. Drain them."},
            {"instruction": "Boil them for one hour."},
        ],
    )
    add_recipe(title="Tagine", ingredients=[{"name": "chicken thighs"}, {"name": "peas"}])


def plan(person: Browser, slug: str, day: str = "2027-01-05") -> dict[str, Any]:
    answer = person.post(ENTRIES, {"slug": slug, "day": day, "slot": "dinner"})
    assert answer.status_code == 201, answer.text
    meal: dict[str, Any] = answer.json()
    return meal


def read(person: Browser) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = person.get(REMINDERS).json()["items"]
    return items


def test_a_soak_stands_on_the_evening_before(join: Join) -> None:
    ada = join()
    plan(ada, "hummus")

    (reminder,) = read(ada)

    assert (reminder["due"], reminder["kind"], reminder["must"]) == ("2027-01-04", "soak", True)
    assert reminder["text"] == "Soak the chickpeas overnight in cold water."
    assert (reminder["step"], reminder["late"]) == (2, False)
    assert reminder["meal"]["recipe"]["slug"] == "hummus"


def test_what_is_planned_too_late_says_so(join: Join) -> None:
    ada = join()
    plan(ada, "hummus", "2027-01-04")

    assert read(ada)[0]["late"] is True


def test_the_meat_leaves_the_freezer_the_day_before(join: Join) -> None:
    ada = join()
    frozen = {"frozen": True}
    ada.post(
        "/me/pantry/items",
        {"items": [{"name": "chicken thighs"} | frozen, {"name": "peas"} | frozen]},
    )
    plan(ada, "tagine")

    # The peas go in the pot as they are.
    (reminder,) = read(ada)

    assert (reminder["kind"], reminder["text"]) == ("thaw", "chicken thighs")
    assert (reminder["due"], reminder["step"]) == ("2027-01-04", None)
    (chicken, _) = ada.get("/me/pantry/items").json()["items"]
    ada.patch(f"/me/pantry/items/{chicken['id']}", {"frozen": False})
    assert read(ada) == []


def test_frozen_and_fresh_are_two_things(join: Join) -> None:
    ada = join()
    for frozen in (True, False, True):
        ada.post(
            "/me/pantry/items",
            {"items": [{"name": "salmon", "quantity": 1, "frozen": frozen}]},
        )

    items = ada.get("/me/pantry/items").json()["items"]
    assert sorted((one["frozen"], one["quantity"]) for one in items) == [(False, "1"), (True, "2")]


def test_the_home_shares_its_reminders(join: Join) -> None:
    ada, bob, eve = join(), join("bob"), join("eve")
    move_in(ada, bob)
    plan(ada, "hummus")

    assert len(read(bob)) == 1
    assert read(eve) == []


def test_the_worker_tells_each_person_once(join: Join, factory: sessionmaker[Session]) -> None:
    ada, bob = join(), join("bob")
    move_in(ada, bob)
    now = datetime.now(UTC).replace(hour=16)
    tomorrow = (now + timedelta(days=1)).date().isoformat()
    later = (now + timedelta(days=4)).date().isoformat()
    meal = plan(ada, "hummus", tomorrow)
    plan(ada, "hummus", later)

    def run(moment: datetime) -> list[int]:
        with factory.begin() as db:
            tell_people(db, moment)
        lines = [person.get("/me/notifications").json()["items"] for person in (ada, bob)]
        return [sum(line["kind"] == "reminder" for line in one) for one in lines]

    # Nobody soaks chickpeas at breakfast.
    assert run(now.replace(hour=8)) == [0, 0]
    assert run(now) == [1, 1]
    ada.post("/me/notifications/read")
    assert run(now) == [1, 1]
    # A meal that moves is told again.
    ada.patch(f"{ENTRIES}/{meal['id']}", {"day": later})
    ada.patch(f"{ENTRIES}/{meal['id']}", {"day": tomorrow})
    assert run(now) == [2, 1]


def test_a_person_can_refuse_to_be_told(join: Join, factory: sessionmaker[Session]) -> None:
    ada = join()
    assert ada.patch("/me/community", {"muted": ["reminder"]}).status_code == 200
    now = datetime.now(UTC).replace(hour=16)
    plan(ada, "hummus", (now + timedelta(days=1)).date().isoformat())

    with factory.begin() as db:
        tell_people(db, now)

    assert ada.get("/me/notifications").json()["items"] == []


def test_a_calendar_takes_them_away(join: Join) -> None:
    ada = join()
    plan(ada, "hummus")

    answer = ada.get("/me/reminders/calendar?today=2027-01-04")

    assert answer.headers["content-type"].startswith("text/calendar")
    lines = answer.text.replace("\r\n ", "").split("\r\n")
    assert lines[0] == "BEGIN:VCALENDAR"
    assert "DTSTART:20270104T190000" in lines
    assert "SUMMARY:Soak: Hummus" in lines
    assert "BEGIN:VALARM" in lines
    assert all(len(line.encode()) <= 75 for line in answer.text.split("\r\n"))


def test_a_program_reads_them(join: Join, browser: Browser) -> None:
    ada = join()
    plan(ada, "hummus")

    assert len(call(browser, create(ada, HOUSEHOLD), REMINDERS).json()["items"]) == 1
    assert call(browser, create(ada, READ), REMINDERS).status_code == 403
