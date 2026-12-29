"""F54: one cooking, several meals, and nothing that waits too long in the fridge."""

from datetime import UTC, datetime, timedelta
from typing import Any

import pytest
from sqlalchemy.orm import Session, sessionmaker

from app.modules.household.pantry import today
from app.modules.reminders.service import tell_people
from tests.features.accounts.test_api_tokens import FILL, HOUSEHOLD, call, create
from tests.features.browser import Browser, error_code
from tests.features.catalog.recipes import AddRecipe
from tests.features.people import Join

BATCHES = "/me/meal-plan/batches"
PREVIEW = f"{BATCHES}/preview"
ENTRIES = "/me/meal-plan/entries"
SUNDAY = "2027-01-03"
WANTED: dict[str, Any] = {
    "slugs": ["chicken-tagine"],
    "cooked_on": SUNDAY,
    "slot": "dinner",
    "people": 2,
    "meals": 4,
}


@pytest.fixture(autouse=True)
def cookbook(add_recipe: AddRecipe) -> None:
    add_recipe()
    add_recipe(title="Jollof", ingredients=[{"name": "long grain rice"}, {"name": "tomatoes"}])
    add_recipe(title="Ceviche", ingredients=[{"name": "white fish"}])
    add_recipe(title="Stew without a number", servings=None)


def keep(person: Browser, **changes: Any) -> list[dict[str, Any]]:  # noqa: ANN401
    answer = person.post(BATCHES, WANTED | changes)
    assert answer.status_code == 201, answer.text
    items: list[dict[str, Any]] = answer.json()["items"]
    return items


def test_one_pot_is_spread_over_the_week(join: Join) -> None:
    ada = join()
    # Friday evening is taken.
    ada.post(ENTRIES, {"slug": "jollof", "day": "2027-01-07", "slot": "dinner"})

    seen = ada.post(PREVIEW, WANTED).json()

    (dish,) = seen["dishes"]
    assert (dish["recipe"]["slug"], dish["servings"], dish["fridge_days"]) == (
        "chicken-tagine",
        8,
        2,
    )
    # Never two evenings in a row, and frozen as soon as the fridge is too short.
    assert [(meal["day"], meal["kept"]) for meal in seen["meals"]] == [
        ("2027-01-03", None),
        ("2027-01-05", "fridge"),
        ("2027-01-08", "freezer"),
        ("2027-01-10", "freezer"),
    ]
    period = "/me/meal-plan?start=2027-01-01&end=2027-01-31"
    assert len(ada.get(period).json()["items"]) == 1

    kept = keep(ada)
    assert len({meal["batch"]["id"] for meal in kept}) == 1
    planned = [meal for meal in ada.get(period).json()["items"] if meal["batch"]]
    assert [meal["batch"]["kept"] for meal in planned] == [None, "fridge", "freezer", "freezer"]
    assert {(meal["servings"], meal["batch"]["cooks"]) for meal in planned} == {(2, 8)}


def test_two_dishes_take_turns_and_rice_waits_one_day_only(join: Join) -> None:
    seen = join().post(PREVIEW, WANTED | {"slugs": ["chicken-tagine", "jollof"]}).json()

    assert [(meal["slug"], meal["day"][-2:], meal["kept"]) for meal in seen["meals"]] == [
        ("chicken-tagine", "03", None),
        ("jollof", "04", "fridge"),
        ("chicken-tagine", "05", "fridge"),
        ("jollof", "06", "freezer"),
    ]
    assert (seen["dishes"][1]["fridge_days"], seen["dishes"][1]["notes"]) == (1, ["rice"])


def test_the_person_can_choose_the_days(join: Join) -> None:
    days = ["2027-01-03", "2027-01-04", "2027-01-06", "2027-01-15"]
    seen = join().post(PREVIEW, WANTED | {"days": days}).json()

    assert [meal["kept"] for meal in seen["meals"]] == [None, "fridge", "freezer", "freezer"]


def test_some_dishes_are_not_for_later(join: Join) -> None:
    ada = join()

    assert error_code(ada.post(PREVIEW, WANTED | {"slugs": ["ceviche"]})) == "not_for_later"
    number = {"slugs": ["stew-without-a-number"]}
    assert error_code(ada.post(BATCHES, WANTED | number)) == "no_servings"
    assert ada.post(BATCHES, WANTED | {"slugs": ["nothing"]}).status_code == 404
    for wrong in (
        {"meals": 1},
        {"meals": 9},
        {"slugs": ["chicken-tagine", "chicken-tagine"]},
        {"slugs": ["chicken-tagine", "jollof", "ceviche"], "meals": 2},
        {"days": ["2027-01-02", "2027-01-04", "2027-01-05", "2027-01-06"]},
        {"days": ["2027-01-03", "2027-01-03", "2027-01-05", "2027-01-06"]},
        {"days": ["2027-01-03"]},
        {"days": ["2027-01-03", "2027-01-04", "2027-01-05", "2027-03-06"]},
    ):
        assert error_code(ada.post(PREVIEW, WANTED | wrong)) == "invalid_request", wrong


def test_the_shopping_is_done_for_the_day_of_the_cooking(join: Join) -> None:
    ada = join()
    keep(ada)

    # All eight portions, though half of them are eaten a week later.
    week = {"start": "2026-12-28", "end": SUNDAY}
    items = ada.post("/me/shopping-lists/from-plan", week).json()["items"]
    assert next(one["quantity"] for one in items if one["name"].startswith("chicken")) == "2.4"
    # And nothing again on the days when it is only warmed.
    after = {"start": "2027-01-04", "end": "2027-01-10"}
    answer = ada.post("/me/shopping-lists/from-plan", after)
    assert error_code(answer) == "nothing_planned"


def test_a_meal_that_moves_is_kept_in_another_way(join: Join) -> None:
    ada = join()
    first, second, *_ = keep(ada)

    def move(meal: dict[str, Any], day: str) -> Any:  # noqa: ANN401
        return ada.patch(f"{ENTRIES}/{meal['id']}", {"day": day})

    assert move(second, "2027-01-09").json()["batch"]["kept"] == "freezer"
    assert move(second, "2027-01-04").json()["batch"]["kept"] == "fridge"
    assert error_code(move(second, "2027-01-02")) == "before_cooking"
    # The first portion can wait too: the cooking stays on its Sunday.
    moved = move(first, "2027-01-04").json()["batch"]
    assert (moved["cooked_on"], moved["kept"]) == (SUNDAY, "fridge")


def test_what_waited_in_the_fridge_is_not_put_off(join: Join) -> None:
    ada = join()
    cooked = today() - timedelta(days=1)
    _, second, *_ = keep(ada, cooked_on=cooked.isoformat())

    late = (cooked + timedelta(days=6)).isoformat()
    answer = ada.patch(f"{ENTRIES}/{second['id']}", {"day": late})
    assert error_code(answer) == "leftover_too_late"


def test_the_whole_cooking_leaves_at_once(join: Join) -> None:
    ada, eve = join(), join("eve")
    batch = keep(ada)[0]["batch"]["id"]

    assert eve.delete(f"{BATCHES}/{batch}").status_code == 404
    assert ada.delete(f"{BATCHES}/{batch}").status_code == 204
    assert ada.get("/me/meal-plan?start=2027-01-01&end=2027-01-31").json()["items"] == []


def test_the_evening_before_speaks_of_the_freezer(
    join: Join, factory: sessionmaker[Session]
) -> None:
    ada = join()
    keep(ada)

    reminders = ada.get("/me/reminders?today=2027-01-03").json()["items"]
    assert [(one["due"], one["kind"], one["text"]) for one in reminders] == [
        ("2027-01-06", "thaw", "Chicken tagine"),
        ("2027-01-08", "thaw", "Chicken tagine"),
    ]

    def told(day: int) -> int:
        with factory.begin() as db:
            tell_people(db, datetime(2027, 1, day, 16, tzinfo=UTC))
        lines = ada.get("/me/notifications").json()["items"]
        return sum(line["kind"] == "reminder" for line in lines)

    assert [told(5), told(6), told(6)] == [0, 1, 1]


def test_a_soak_is_for_the_day_of_the_cooking_and_said_once(
    join: Join, add_recipe: AddRecipe
) -> None:
    add_recipe(
        title="Chickpea stew",
        steps=[
            {"instruction": "Soak the chickpeas overnight in cold water."},
            {"instruction": "Simmer for one hour."},
        ],
    )
    ada = join()
    keep(ada, slugs=["chickpea-stew"], cooked_on="2027-01-04", meals=2)

    reminders = ada.get("/me/reminders?today=2027-01-03").json()["items"]
    assert [(one["due"], one["kind"]) for one in reminders] == [("2027-01-03", "soak")]
    assert reminders[0]["meal"]["day"] == "2027-01-04"


def test_a_program_prepares_and_keeps(join: Join, browser: Browser) -> None:
    ada = join()
    reader, writer = create(ada, HOUSEHOLD), create(ada, FILL)

    assert call(browser, reader, PREVIEW, WANTED).status_code == 200
    assert call(browser, reader, BATCHES, WANTED).status_code == 403
    assert len(call(browser, writer, BATCHES, WANTED).json()["items"]) == 4
