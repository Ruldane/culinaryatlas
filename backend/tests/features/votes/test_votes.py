"""F49: some dishes, one vote each, one winner."""

from datetime import date, timedelta
from typing import Any

import pytest
from sqlalchemy import text
from sqlalchemy.orm import Session, sessionmaker

from app.modules.votes.service import announce
from tests.features.accounts.test_api_tokens import FILL, HOUSEHOLD, call, create
from tests.features.browser import Browser, error_code
from tests.features.catalog.recipes import AddRecipe
from tests.features.homes.test_homes import move_in
from tests.features.people import Join

VOTES = "/me/home/votes"
TODAY = date.today().isoformat()
NEW: dict[str, Any] = {"slugs": ["pancakes", "ratatouille", "dal"], "day": TODAY}


@pytest.fixture(autouse=True)
def cookbook(add_recipe: AddRecipe) -> None:
    add_recipe(title="Pancakes", ingredients=[{"name": "flour"}, {"name": "peanut butter"}])
    add_recipe(title="Ratatouille", ingredients=[{"name": "aubergines"}])
    quick = {"prep_minutes": 10, "cook_minutes": 25, "total_minutes": 35}
    add_recipe(title="Dal", ingredients=[{"name": "red lentils"}], **quick)


@pytest.fixture
def home(join: Join) -> tuple[Browser, Browser, Browser]:
    people = join(), join("bob"), join("eve")
    move_in(*people)
    return people


def start(person: Browser, **changes: Any) -> dict[str, Any]:  # noqa: ANN401
    response = person.post(VOTES, NEW | changes)
    assert response.status_code == 201, response.text
    answer: dict[str, Any] = response.json()
    return answer


def choose(person: Browser, vote: dict[str, Any], slug: str) -> Any:  # noqa: ANN401
    return person.post(f"{VOTES}/{vote['id']}/ballot", {"slug": slug})


def test_everyone_votes_then_the_winner_is_there(home: tuple[Browser, ...]) -> None:
    ada, bob, eve = home
    vote = start(ada)
    assert (vote["open"], vote["voted"], vote["members"]) == (True, 0, 3)
    assert bob.get("/me/notifications").json()["items"][0]["kind"] == "vote"

    choose(ada, vote, "dal")
    seen = choose(bob, vote, "ratatouille").json()
    # Nobody follows the crowd: the count waits for the end.
    assert [one["votes"] for one in seen["dishes"]] == [None, None, None]
    assert (seen["mine"], seen["winner"], seen["voted"]) == ("ratatouille", None, 2)
    # A vote can change while it is open.
    assert choose(bob, vote, "dal").json()["mine"] == "dal"

    last = choose(eve, vote, "pancakes").json()
    assert (last["open"], last["winner"]) == (False, "dal")
    assert [one["votes"] for one in last["dishes"]] == [1, 0, 2]
    assert error_code(choose(ada, vote, "pancakes")) == "vote_closed"
    assert ada.get("/me/notifications").json()["items"][0]["kind"] == "winner"


def test_a_dish_that_leaves_the_site_takes_its_votes_along(
    home: tuple[Browser, ...], factory: sessionmaker[Session]
) -> None:
    ada, bob, eve = home
    vote = start(ada)
    choose(ada, vote, "dal")
    # Its author closed their account.
    with factory.begin() as db:
        db.execute(text("DELETE FROM recipes WHERE slug = 'dal'"))

    # Ada is asked again, rather than counted for a dish that nobody can cook.
    (seen,) = ada.get(VOTES).json()["items"]
    assert (seen["voted"], seen["mine"], len(seen["dishes"])) == (0, None, 2)
    choose(bob, vote, "pancakes")
    assert choose(eve, vote, "pancakes").json()["open"] is True
    assert choose(ada, vote, "ratatouille").json()["winner"] == "pancakes"


def test_an_equal_count_goes_to_the_first_dish(home: tuple[Browser, ...]) -> None:
    ada, bob, eve = home
    vote = start(ada)
    choose(ada, vote, "dal")
    choose(bob, vote, "ratatouille")

    assert choose(eve, vote, "pancakes").json()["winner"] == "pancakes"


def test_the_hour_closes_a_vote(
    home: tuple[Browser, ...], db: Session, factory: sessionmaker[Session]
) -> None:
    ada, bob, _ = home
    vote = start(ada)
    choose(ada, vote, "dal")
    db.execute(text("UPDATE home_votes SET closes_at = now()"))
    db.commit()

    (seen,) = bob.get(VOTES).json()["items"]
    assert (seen["open"], seen["winner"]) == (False, "dal")
    for _again in range(2):
        with factory.begin() as work:
            announce(work)
    kinds = [one["kind"] for one in bob.get("/me/notifications").json()["items"]]
    assert kinds.count("winner") == 1


def test_a_vote_without_a_ballot_has_no_winner(home: tuple[Browser, ...], db: Session) -> None:
    start(home[0])
    db.execute(text("UPDATE home_votes SET closes_at = now()"))
    db.commit()

    assert home[1].get(VOTES).json()["items"][0]["winner"] is None


def test_each_one_sees_their_own_warning(home: tuple[Browser, ...]) -> None:
    ada, bob, _ = home
    bob.patch("/me/preferences", {"excluded_groups": ["peanuts"]})
    start(ada)

    warnings = [
        [one["left_out"] for one in person.get(VOTES).json()["items"][0]["dishes"]]
        for person in (ada, bob)
    ]
    assert warnings == [[[], [], []], [["peanuts"], [], []]]


def test_the_site_can_choose_the_dishes(home: tuple[Browser, ...]) -> None:
    ada = home[0]
    ada.patch("/me/preferences", {"excluded_groups": ["peanuts"]})
    ada.post("/me/pantry/items", {"items": [{"name": "red lentils"}]})

    vote = start(ada, slugs=[])

    # The pantry speaks first, and what the person leaves out never comes.
    assert [one["recipe"]["slug"] for one in vote["dishes"]] == ["dal", "ratatouille"]


def test_a_vote_belongs_to_its_home(home: tuple[Browser, ...], join: Join) -> None:
    ada, bob, _ = home
    stranger = join("stranger")
    vote = start(ada)

    assert error_code(stranger.get(VOTES)) == error_code(stranger.post(VOTES, NEW)) == "no_home"
    move_in(stranger)
    assert stranger.get(VOTES).json()["items"] == []
    assert choose(stranger, vote, "dal").status_code == 404
    assert error_code(choose(bob, vote, "unknown")) == "not_found"
    assert error_code(bob.delete(f"{VOTES}/{vote['id']}")) == "not_yours"
    assert ada.delete(f"{VOTES}/{vote['id']}").status_code == 204


@pytest.mark.parametrize(
    ("changes", "status", "code"),
    [
        ({"slugs": ["dal"]}, 422, "invalid_request"),
        ({"slugs": ["dal", "dal"]}, 422, "invalid_request"),
        ({"slugs": ["dal", "unknown"]}, 404, "not_found"),
        ({"minutes": 1}, 422, "invalid_request"),
        (
            {"day": (date.today() + timedelta(days=60)).isoformat()},
            422,
            "invalid_request",
        ),
    ],
)
def test_refuses_what_makes_no_vote(
    home: tuple[Browser, ...], changes: dict[str, Any], status: int, code: str
) -> None:
    answer = home[0].post(VOTES, NEW | changes)
    assert (answer.status_code, error_code(answer)) == (status, code)


def test_one_vote_at_a_time(home: tuple[Browser, ...]) -> None:
    start(home[0])
    assert error_code(home[1].post(VOTES, NEW)) == "vote_open"


def test_a_program_starts_a_vote_and_votes(home: tuple[Browser, ...], browser: Browser) -> None:
    writer = create(home[0], FILL, HOUSEHOLD)
    vote = call(browser, writer, VOTES, NEW).json()
    path = f"{VOTES}/{vote['id']}/ballot"

    assert call(browser, writer, path, {"slug": "dal"}).json()["mine"] == "dal"
    assert len(call(browser, writer, VOTES).json()["items"]) == 1
