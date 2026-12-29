"""F27: write down what was cooked."""

from collections.abc import Callable
from datetime import date, timedelta
from typing import Any

import pytest
from sqlalchemy import text
from sqlalchemy.orm import Session

from tests.features.browser import Browser, error_code
from tests.features.catalog.recipes import AddRecipe
from tests.features.people import Join

PATH = "/me/journal"
TODAY = date.today()  # noqa: DTZ011


def cook(person: Browser, slug: str = "chicken-tagine", **changes: Any) -> Any:  # noqa: ANN401
    return person.post(PATH, {"slug": slug, "cooked_on": str(TODAY)} | changes)


def test_a_dish_is_kept_with_what_to_change_next_time(join: Join, add_recipe: AddRecipe) -> None:
    add_recipe()
    ada = join()

    kept = cook(ada, rating=4, note=" Good. ", next_time="Less salt")

    assert kept.status_code == 201, kept.text
    (entry,) = ada.get(PATH).json()["items"]
    assert entry == kept.json()
    assert (entry["title"], entry["rating"]) == ("Chicken tagine", 4)
    assert (entry["note"], entry["next_time"]) == ("Good.", "Less salt")
    assert entry["recipe"]["slug"] == "chicken-tagine"


def test_the_latest_day_comes_first_and_one_recipe_can_be_read_alone(
    join: Join, add_recipe: AddRecipe
) -> None:
    add_recipe()
    add_recipe(title="Harira")
    ada = join()
    cook(ada, "harira", cooked_on=str(TODAY - timedelta(days=9)))
    cook(ada)
    cook(ada, "harira", cooked_on=str(TODAY - timedelta(days=3)))

    titles = [entry["title"] for entry in ada.get(PATH).json()["items"]]

    assert titles == ["Chicken tagine", "Harira", "Harira"]
    assert len(ada.get(PATH, params={"slug": "harira"}).json()["items"]) == 2


def test_a_long_journal_is_read_by_pages(join: Join, add_recipe: AddRecipe, db: Session) -> None:
    add_recipe()
    ada = join()
    cook(ada)
    db.execute(
        text(
            "INSERT INTO cooked_meals (user_id, title, cooked_on) "
            "SELECT user_id, 'Old ' || n, cooked_on - n FROM cooked_meals, generate_series(1, 40) n"
        )
    )
    db.commit()

    first = ada.get(PATH).json()
    second = ada.get(PATH, params={"before": first["next_before"]}).json()

    titles = [entry["title"] for entry in first["items"] + second["items"]]
    assert titles == ["Chicken tagine", *(f"Old {n}" for n in range(1, 41))]
    assert second["next_before"] is None


def test_an_entry_can_be_corrected_and_deleted(join: Join, add_recipe: AddRecipe) -> None:
    add_recipe()
    ada = join()
    entry = cook(ada, rating=2, note="Dry").json()

    changed = ada.patch(f"{PATH}/{entry['id']}", {"rating": None, "next_time": "Cover it"}).json()

    assert (changed["rating"], changed["note"], changed["next_time"]) == (None, "Dry", "Cover it")
    assert ada.delete(f"{PATH}/{entry['id']}").status_code == 204
    assert ada.get(PATH).json()["items"] == []


def test_a_hidden_recipe_leaves_its_name(join: Join, add_recipe: AddRecipe, db: Session) -> None:
    add_recipe()
    ada = join()
    cook(ada)
    db.execute(text("UPDATE recipes SET retracted_at = now()"))
    db.commit()

    (entry,) = ada.get(PATH).json()["items"]

    assert (entry["title"], entry["recipe"]) == ("Chicken tagine", None)


@pytest.mark.parametrize(
    ("changes", "status"),
    [
        ({"slug": "nothing"}, 404),
        ({"rating": 6}, 422),
        ({"cooked_on": str(TODAY + timedelta(days=5))}, 422),
    ],
)
def test_what_makes_no_sense_is_refused(
    join: Join, add_recipe: AddRecipe, changes: dict[str, Any], status: int
) -> None:
    add_recipe()
    assert cook(join(), **changes).status_code == status


def test_a_journal_is_private(
    join: Join, add_recipe: AddRecipe, browser: Browser, scalar: Callable[..., Any]
) -> None:
    add_recipe()
    ada, bob = join(), join("bob")
    entry = cook(ada).json()

    assert bob.get(PATH).json()["items"] == []
    assert error_code(bob.patch(f"{PATH}/{entry['id']}", {"note": "x"})) == "not_found"
    assert bob.delete(f"{PATH}/{entry['id']}").status_code == 404
    assert bob.get(PATH, params={"before": entry["id"]}).status_code == 404
    assert browser.get(PATH).status_code == 401
    assert scalar("SELECT count(*) FROM cooked_meals") == 1
