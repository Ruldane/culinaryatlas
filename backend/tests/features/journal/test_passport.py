"""F28: the countries that a person has cooked."""

from datetime import date, timedelta

from sqlalchemy import text
from sqlalchemy.orm import Session

from tests.features.catalog.recipes import AddRecipe
from tests.features.journal.test_journal import TODAY, cook
from tests.features.people import Join

PATH = "/me/passport"


def _days_ago(days: int) -> str:
    return str(date.fromordinal((TODAY - timedelta(days=days)).toordinal()))


def test_every_country_cooked_leaves_a_stamp(join: Join, add_recipe: AddRecipe) -> None:
    add_recipe()
    add_recipe(title="Harira")
    add_recipe(title="Anzac biscuits", countries=["AU", "NZ"], terms=[])
    ada = join()
    cook(ada, cooked_on=_days_ago(8))
    cook(ada, "harira", cooked_on=_days_ago(2))
    cook(ada, "anzac-biscuits")

    stamps = ada.get(PATH).json()["stamps"]

    assert [stamp["code"] for stamp in stamps] == ["NZ", "AU", "MA"]
    assert stamps[-1] == {
        "code": "MA",
        "name": "Morocco",
        "continent": "Africa",
        "times": 2,
        "first_on": _days_ago(8),
        "dishes": ["Chicken tagine", "Harira"],
    }


def test_the_passport_shows_progress_and_where_to_go_next(
    join: Join, add_recipe: AddRecipe
) -> None:
    add_recipe()
    add_recipe(title="Mafe", countries=["SN"], terms=[])
    add_recipe(title="Thieboudienne", countries=["SN"], terms=[])
    add_recipe(title="Ceviche", countries=["PE"], terms=[], ingredients=[{"name": "fish"}])
    ada = join()
    ada.patch("/me/preferences", {"excluded_groups": ["fish"]})
    cook(ada)

    passport = ada.get(PATH).json()

    assert passport["continents"] == [
        {"name": "Africa", "cooked": 1, "total": 2},
        {"name": "South America", "cooked": 0, "total": 1},
    ]
    # One dish for each new country, and nothing that the person leaves out.
    assert [recipe["title"] for recipe in passport["next"]] == ["Thieboudienne"]


def test_a_stamp_stays_when_the_recipe_leaves(
    join: Join, add_recipe: AddRecipe, db: Session
) -> None:
    add_recipe()
    ada, bob = join(), join("bob")
    cook(ada)
    db.execute(text("UPDATE recipes SET retracted_at = now()"))
    db.commit()

    assert [stamp["code"] for stamp in ada.get(PATH).json()["stamps"]] == ["MA"]
    assert bob.get(PATH).json()["stamps"] == []
