"""F38: a dish sent as a postcard, opened without an account."""

from typing import Any

import pytest
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.sitewide.privacy.retention import forget_old
from tests.features.browser import Browser, error_code
from tests.features.catalog.recipes import AddRecipe
from tests.features.community.conftest import kinds
from tests.features.people import Join

CARD = {"slug": "chicken-tagine", "to": "Rose", "words": "The market smells of cumin."}


def write_card(cook: Browser, **changes: Any) -> Any:  # noqa: ANN401
    response = cook.post("/me/postcards", CARD | changes)
    assert response.status_code == 201, response.text
    return response.json()


def use_link(browser: Browser, secret: str, action: str = "open") -> Any:  # noqa: ANN401
    return browser.post(f"/postcards/{action}", headers={"X-Link-Secret": secret})


def test_a_card_is_opened_without_an_account(
    join: Join, browser: Browser, add_recipe: AddRecipe
) -> None:
    add_recipe()
    ada = join()
    sent = write_card(ada)

    card = use_link(browser, sent["secret"]).json()

    assert (card["to"], card["words"], card["signature"]) == ("Rose", CARD["words"], "Ada")
    assert card["country"] == {"code": "MA", "name": "Morocco"}
    assert card["recipe"]["slug"] == "chicken-tagine"
    assert "email" not in card


def test_the_sender_learns_once_that_it_was_opened(
    join: Join, browser: Browser, add_recipe: AddRecipe
) -> None:
    add_recipe()
    ada = join()
    sent = write_card(ada, signature="Your Ada")
    (before,) = ada.get("/me/postcards").json()["items"]

    first = use_link(browser, sent["secret"]).json()
    ada.post("/me/notifications/read")
    again = use_link(browser, sent["secret"]).json()

    (after,) = ada.get("/me/postcards").json()["items"]
    assert before["opened_at"] is None
    assert after["opened_at"] is not None
    assert first["signature"] == again["signature"] == "Your Ada"
    assert kinds(ada) == ["postcard"]


def test_who_receives_a_card_can_throw_it_away(
    join: Join, browser: Browser, add_recipe: AddRecipe
) -> None:
    add_recipe()
    ada = join()
    secret = write_card(ada)["secret"]

    assert use_link(browser, secret, "throw-away").status_code == 204

    assert use_link(browser, secret).status_code == 404
    assert ada.get("/me/postcards").json()["items"] == []


def test_a_card_stays_when_the_recipe_leaves(
    join: Join, browser: Browser, db: Session, add_recipe: AddRecipe
) -> None:
    add_recipe()
    secret = write_card(join())["secret"]
    db.execute(text("UPDATE recipes SET retracted_at = now()"))
    db.commit()

    card = use_link(browser, secret).json()

    assert (card["words"], card["recipe"]) == (CARD["words"], None)


def test_only_the_sender_sees_and_deletes_their_cards(
    join: Join, browser: Browser, add_recipe: AddRecipe
) -> None:
    add_recipe()
    ada, eve = join("ada"), join("eve")
    sent = write_card(ada)
    path = f"/me/postcards/{sent['postcard']['id']}"

    assert eve.get("/me/postcards").json()["items"] == []
    assert eve.delete(path).status_code == 404
    assert ada.delete(path).status_code == 204
    assert use_link(browser, sent["secret"]).status_code == 404


@pytest.mark.parametrize(
    "change",
    [
        {"words": ""},
        {"words": "x" * 601},
        {"words": "Look at https://example.com"},
        {"to": "www.example.com"},
        {"to": "<b>Rose</b>"},
        {"email": "rose@example.com"},
    ],
)
def test_an_unusable_card_is_refused(
    change: dict[str, str], join: Join, add_recipe: AddRecipe
) -> None:
    add_recipe()

    assert join().post("/me/postcards", CARD | change).status_code == 422


def test_the_link_and_the_number_of_cards_are_protected(
    join: Join, browser: Browser, db: Session, add_recipe: AddRecipe
) -> None:
    add_recipe()
    ada = join()
    secret = write_card(ada)["secret"]
    stored = db.execute(text("SELECT postcards::text FROM postcards")).scalar_one()
    db.execute(
        text(
            "INSERT INTO postcards (user_id, recipe_id, link_hash, recipient, words, signature) "
            "SELECT user_id, recipe_id, sha256(n::text::bytea), 'x', 'x', 'x' "
            "FROM postcards, generate_series(1, 99) AS n"
        )
    )
    db.commit()

    refused = ada.post("/me/postcards", CARD)

    assert secret not in stored
    assert (refused.status_code, error_code(refused)) == (409, "too_many_postcards")
    assert use_link(browser, "y" * 43).status_code == 404


def test_a_card_lives_ninety_days(
    join: Join, browser: Browser, db: Session, add_recipe: AddRecipe
) -> None:
    add_recipe()
    secret = write_card(join())["secret"]
    db.execute(text("UPDATE postcards SET created_at = now() - interval '91 days'"))
    db.commit()

    assert use_link(browser, secret).status_code == 404
    forget_old(db)
    assert db.scalar(text("SELECT count(*) FROM postcards")) == 0
