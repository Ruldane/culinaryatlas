"""F37: two distant kitchens cook the same dish and sit down together."""

from datetime import UTC, datetime, timedelta
from typing import Any

import pytest
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.sitewide.privacy.retention import forget_old
from tests.features.browser import Browser, error_code
from tests.features.catalog.recipes import AddRecipe
from tests.features.community.conftest import kinds
from tests.features.people import Join


def at(**later: float) -> str:
    return (datetime.now(UTC) + timedelta(**later)).isoformat()


def plan(cook: Browser, **changes: Any) -> Any:  # noqa: ANN401
    response = cook.post(
        "/me/dinners", {"slug": "chicken-tagine", "serve_at": at(hours=3)} | changes
    )
    assert response.status_code == 201, response.text
    return response.json()


def guest(browser: Browser, secret: str, body: Any = None) -> Any:  # noqa: ANN401
    headers = {"X-Link-Secret": secret}
    if body is None:
        return browser.get("/dinners/guest", headers=headers)
    return browser.post("/dinners/guest/progress", body, headers=headers)


def test_a_friend_without_an_account_shares_the_plan_and_the_clock(
    join: Join, browser: Browser, add_recipe: AddRecipe
) -> None:
    add_recipe()
    ada = join()
    planned = plan(ada)

    room = guest(browser, planned["secret"]).json()

    assert (room["mine"], room["host"]["name"], room["recipe"]["slug"]) == (
        "guest",
        "Ada",
        "chicken-tagine",
    )
    assert [step["instruction"] for step in room["steps"]] == [
        "Brown the chicken.",
        "Cover and simmer.",
    ]
    assert room["serve_at"] == planned["dinner"]["serve_at"]
    now = datetime.fromisoformat(room["now"])
    assert abs((datetime.now(UTC) - now).total_seconds()) < 60


def test_each_kitchen_sees_how_far_the_other_one_is(
    join: Join, browser: Browser, add_recipe: AddRecipe
) -> None:
    add_recipe()
    ada = join()
    planned = plan(ada)
    path = f"/me/dinners/{planned['dinner']['id']}"
    assert ada.get(path).json()["guest"] == {
        "name": None, "joined": False, "steps_done": 0, "seated": False,
    }  # fmt: skip

    guest(browser, planned["secret"], {"name": "Grandma", "steps_done": 1})
    guest(browser, planned["secret"], {"seated": True})
    ada.post(f"{path}/progress", {"steps_done": 2})

    room = ada.get(path).json()
    assert room["guest"] == {"name": "Grandma", "joined": True, "steps_done": 1, "seated": True}
    assert room["host"]["steps_done"] == 2
    assert guest(browser, planned["secret"]).json()["host"]["steps_done"] == 2
    assert kinds(ada) == ["dinner"]


def test_a_late_dish_moves_the_meal_for_both(
    join: Join, browser: Browser, add_recipe: AddRecipe
) -> None:
    add_recipe()
    ada = join()
    planned = plan(ada)
    before = datetime.fromisoformat(planned["dinner"]["serve_at"])

    moved = ada.post(f"/me/dinners/{planned['dinner']['id']}/move", {"minutes": 10}).json()

    assert datetime.fromisoformat(moved["serve_at"]) - before == timedelta(minutes=10)
    assert guest(browser, planned["secret"]).json()["serve_at"] == moved["serve_at"]


def test_a_new_link_closes_the_old_one(join: Join, browser: Browser, add_recipe: AddRecipe) -> None:
    add_recipe()
    ada = join()
    planned = plan(ada)

    fresh = ada.post(f"/me/dinners/{planned['dinner']['id']}/link").json()["secret"]

    assert guest(browser, planned["secret"]).status_code == 404
    assert guest(browser, fresh).status_code == 200
    assert guest(browser, "x" * 43).status_code == 404


def test_the_link_is_never_stored(join: Join, db: Session, add_recipe: AddRecipe) -> None:
    add_recipe()
    secret = plan(join())["secret"]

    assert secret not in db.execute(text("SELECT dinners::text FROM dinners")).scalar_one()


def test_a_dinner_belongs_to_its_host(join: Join, add_recipe: AddRecipe) -> None:
    add_recipe()
    ada, eve = join("ada"), join("eve")
    path = f"/me/dinners/{plan(ada)['dinner']['id']}"

    assert eve.get(path).status_code == 404
    assert eve.post(f"{path}/move", {"minutes": 5}).status_code == 404
    assert eve.delete(path).status_code == 404
    assert eve.get("/me/dinners").json()["items"] == []
    assert ada.get("/me/dinners").json()["items"][0]["recipe"]["title"] == "Chicken tagine"
    assert ada.delete(path).status_code == 204
    assert ada.get(path).status_code == 404


@pytest.mark.parametrize(
    ("change", "status"),
    [
        ({"serve_at": at(hours=-1)}, 422),
        ({"serve_at": at(days=90)}, 422),
        ({"serve_at": "2027-01-01T20:00:00"}, 422),
        ({"slug": "nothing"}, 404),
        ({"guest": "bob"}, 422),
    ],
)
def test_an_impossible_dinner_is_refused(
    change: dict[str, Any], status: int, join: Join, add_recipe: AddRecipe
) -> None:
    add_recipe()
    body = {"slug": "chicken-tagine", "serve_at": at(hours=3)} | change

    assert join().post("/me/dinners", body).status_code == status


def test_progress_stays_inside_the_recipe(
    join: Join, browser: Browser, add_recipe: AddRecipe
) -> None:
    add_recipe()
    planned = plan(join())

    refused = guest(browser, planned["secret"], {"steps_done": 3})

    assert (refused.status_code, error_code(refused)) == (422, "invalid_request")


def test_the_number_of_dinners_is_limited(join: Join, add_recipe: AddRecipe) -> None:
    add_recipe()
    ada = join()
    for _ in range(20):
        plan(ada)

    refused = ada.post("/me/dinners", {"slug": "chicken-tagine", "serve_at": at(hours=3)})

    assert (refused.status_code, error_code(refused)) == (409, "too_many_dinners")


def test_an_old_dinner_is_forgotten(join: Join, db: Session, add_recipe: AddRecipe) -> None:
    add_recipe()
    ada = join()
    plan(ada)
    db.execute(text("UPDATE dinners SET serve_at = now() - interval '31 days'"))

    forget_old(db)
    db.commit()

    assert ada.get("/me/dinners").json()["items"] == []
