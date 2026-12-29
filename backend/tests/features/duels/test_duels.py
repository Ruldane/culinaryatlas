"""F42: two versions of one dish, and a vote."""

from datetime import timedelta
from typing import Any

import pytest
from sqlalchemy import text
from sqlalchemy.orm import Session

from tests.features.browser import Browser, error_code
from tests.features.catalog.recipes import AddRecipe
from tests.features.journal.test_journal import TODAY, cook
from tests.features.people import Join

PATH = "/duels"
PAIR = {"left": "chicken-tagine", "right": "harira"}


@pytest.fixture(autouse=True)
def dishes(add_recipe: AddRecipe) -> None:
    add_recipe()
    add_recipe(title="Harira")


def start(person: Browser, **changes: Any) -> Any:  # noqa: ANN401
    body = PAIR | {"closes_on": str(TODAY + timedelta(days=14))} | changes
    return person.post(PATH, body)


def cook_both(person: Browser) -> None:
    cook(person)
    cook(person, "harira")


def test_only_who_cooked_both_can_vote(join: Join) -> None:
    ada = join()
    duel = start(ada).json()
    vote = f"{PATH}/{duel['id']}/vote"
    cook(ada)

    early = ada.post(vote, {"slug": "harira"})
    cook(ada, "harira")
    done = ada.post(vote, {"slug": "harira"})

    assert (duel["can_vote"], duel["left"]["cooked"], duel["voters"]) == (False, False, 0)
    assert (early.status_code, error_code(early)) == (409, "cook_both_first")
    assert done.status_code == 200, done.text
    assert (done.json()["my_vote"], done.json()["right"]["votes"]) == ("harira", 1)


def test_the_score_waits_for_the_vote_of_the_person(join: Join) -> None:
    ada, eve = join("ada"), join("eve")
    vote = f"{PATH}/{start(ada).json()['id']}/vote"
    cook_both(ada)
    cook_both(eve)
    ada.post(vote, {"slug": "harira"})

    (hidden,) = eve.get(PATH).json()["items"]
    eve.post(vote, {"slug": "harira"})
    seen = eve.post(vote, {"slug": "chicken-tagine"}).json()

    assert (hidden["voters"], hidden["left"]["votes"], hidden["right"]["votes"]) == (1, None, None)
    # A change of mind is not a second vote.
    assert (seen["voters"], seen["left"]["votes"], seen["right"]["votes"]) == (2, 1, 1)


def test_the_end_closes_the_vote_and_shows_the_score(join: Join, db: Session) -> None:
    ada, eve = join("ada"), join("eve")
    duel = start(ada).json()
    cook_both(ada)
    cook_both(eve)
    ada.post(f"{PATH}/{duel['id']}/vote", {"slug": "harira"})
    db.execute(text("UPDATE duels SET closes_on = current_date - 2"))
    db.commit()

    late = eve.post(f"{PATH}/{duel['id']}/vote", {"slug": "harira"})

    assert (late.status_code, error_code(late)) == (409, "duel_closed")
    (closed,) = eve.get(PATH).json()["items"]
    assert (closed["closed"], closed["right"]["votes"], closed["can_vote"]) == (True, 1, False)


def test_two_dishes_meet_once_in_any_order(join: Join) -> None:
    ada = join()
    start(ada)

    again = start(ada, left="harira", right="chicken-tagine")

    assert (again.status_code, error_code(again)) == (409, "duel_exists")


@pytest.mark.parametrize(
    "changes",
    [
        {"right": "chicken-tagine"},
        {"closes_on": str(TODAY)},
        {"closes_on": str(TODAY + timedelta(days=99))},
    ],
)
def test_a_duel_needs_two_dishes_and_some_time(join: Join, changes: dict[str, str]) -> None:
    assert start(join(), **changes).status_code == 422


def test_a_dish_from_outside_gets_no_vote(join: Join, add_recipe: AddRecipe) -> None:
    add_recipe(title="Miso soup")
    ada = join()
    duel = start(ada).json()
    cook_both(ada)

    assert ada.post(f"{PATH}/{duel['id']}/vote", {"slug": "miso-soup"}).status_code == 422
    assert start(ada, right="nothing").status_code == 404


def test_a_duel_goes_away_only_before_the_others_vote(join: Join) -> None:
    ada, eve = join("ada"), join("eve")
    duel = start(ada).json()
    assert eve.delete(f"{PATH}/{duel['id']}").status_code == 404
    cook_both(eve)
    eve.post(f"{PATH}/{duel['id']}/vote", {"slug": "harira"})

    refused = ada.delete(f"{PATH}/{duel['id']}")

    assert (refused.status_code, error_code(refused)) == (409, "duel_has_votes")
    assert duel["can_withdraw"]
    assert not ada.get(PATH).json()["items"][0]["can_withdraw"]


def test_a_hidden_dish_hides_the_duel(join: Join, db: Session) -> None:
    ada = join()
    duel = start(ada).json()
    db.execute(text("UPDATE recipes SET retracted_at = now() WHERE slug = 'harira'"))
    db.commit()

    assert ada.get(PATH).json()["items"] == []
    assert ada.post(f"{PATH}/{duel['id']}/vote", {"slug": "harira"}).status_code == 404


def test_five_open_duels_are_enough(join: Join, add_recipe: AddRecipe) -> None:
    ada = join()
    for number in range(6):
        add_recipe(title=f"Soup {number}")
    answers = [start(ada, right=f"soup-{number}").status_code for number in range(6)]

    assert answers == [201] * 5 + [409]
