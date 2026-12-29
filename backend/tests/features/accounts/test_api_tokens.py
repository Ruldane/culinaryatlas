"""F26: access tokens for other programs, such as the MCP server."""

from typing import Any
from uuid import uuid4

import pytest
from sqlalchemy import text
from sqlalchemy.orm import Session

from tests.features.browser import Browser, error_code
from tests.features.catalog.recipes import AddRecipe
from tests.features.mailbox import Mailbox
from tests.features.people import Join

READ, RUN = "recipe:read", "assistant:run"
KITCHEN, CHANGE = "kitchen:read", "kitchen:write"
HOUSEHOLD, FILL = "household:read", "household:write"


def create(cook: Browser, *scopes: str, days: int = 30) -> str:
    response = cook.post(
        "/me/tokens", {"name": "My helper", "scopes": scopes or [READ, RUN], "days": days}
    )
    assert response.status_code == 201, response.text
    token = response.json()["token"]
    assert isinstance(token, str)
    return token


def call(browser: Browser, token: str, path: str, body: Any = None) -> Any:  # noqa: ANN401
    """Call as a program does: no cookie, no CSRF token and no origin."""
    headers = {"Authorization": f"Bearer {token}", "Idempotency-Key": str(uuid4())}
    method = "POST" if body else "GET"
    return browser.client.request(method, f"/api/v1{path}", headers=headers, json=body)


def test_a_token_is_shown_once_and_only_its_hash_is_kept(join: Join, db: Session) -> None:
    ada = join()

    token = create(ada, READ)

    assert token.startswith("culinary_")
    (item,) = ada.get("/me/tokens").json()["items"]
    assert (item["name"], item["scopes"], item["last_used_at"]) == ("My helper", [READ], None)
    assert token not in ada.get("/me/tokens").text
    stored = db.execute(text("SELECT api_tokens::text FROM api_tokens")).scalar_one()
    assert token not in stored


def test_a_token_reads_recipes_and_adapts_them(
    join: Join, browser: Browser, mailbox: Mailbox, add_recipe: AddRecipe
) -> None:
    add_recipe(title="Lentil soup")
    ada = join()
    token = create(ada)

    assert call(browser, token, "/recipes").json()["total"] == 1
    started = call(
        browser, token, "/assistant/runs", {"question": "milder", "recipe": "lentil-soup"}
    )
    assert started.status_code == 202, started.text
    mailbox.deliver()
    run = call(browser, token, f"/assistant/runs/{started.json()['id']}").json()

    assert run["answer"]["recipe"]["origin"] == "ai"
    assert ada.get("/recipes").json()["total"] == 1
    assert ada.get("/me/tokens").json()["items"][0]["last_used_at"] is not None


@pytest.mark.parametrize(
    ("scope", "path"),
    [
        (RUN, "/recipes"),
        (RUN, "/matches?have=egg"),
        (READ, "/assistant/runs"),
        (READ, "/me/dinners"),
        (CHANGE, "/me/dinners"),
        (KITCHEN, "/me/pantry/items"),
        (FILL, "/me/pantry/items"),
        (KITCHEN, "/me/ideas/waste?start=2026-12-29"),
        (KITCHEN, "/me/ideas/next-buys"),
        (KITCHEN, "/me/journal"),
        (KITCHEN, "/me/passport"),
        (KITCHEN, "/me/meal-plan?start=2026-12-29&end=2026-12-30"),
        (KITCHEN, "/me/shopping-lists"),
        (KITCHEN, "/me/favorites"),
        (KITCHEN, "/me/suggestions"),
        (HOUSEHOLD, "/ideas/timeline?slug=x"),
        (HOUSEHOLD, "/recipes/x/cousins"),
    ],
)
def test_a_token_does_only_what_it_was_made_for(
    scope: str, path: str, join: Join, browser: Browser
) -> None:
    token = create(join(), scope)
    body = {"question": "a soup"} if path == "/assistant/runs" else None

    response = call(browser, token, path, body)

    assert (response.status_code, error_code(response)) == (403, "scope_missing")


def test_reading_the_kitchen_and_changing_it_are_two_permissions(
    join: Join, browser: Browser, add_recipe: AddRecipe
) -> None:
    add_recipe()
    ada = join()
    body = {"slug": "chicken-tagine", "serve_at": "2999-01-01T20:00:00Z"}
    reads, changes = create(ada, KITCHEN), create(ada, CHANGE)

    assert call(browser, reads, "/me/dinners").status_code == 200
    assert error_code(call(browser, reads, "/me/dinners", body)) == "scope_missing"
    # Too far away, so refused by the dinner itself: the permission was enough.
    assert error_code(call(browser, changes, "/me/dinners", body)) == "invalid_request"


@pytest.mark.parametrize(
    "path",
    [
        "/me",
        "/me/tokens",
        "/me/preferences",
        "/studio/recipes",
        "/assistant/threads",
        "/me/collections",
        "/conversations",
        "/me/export",
    ],
)
def test_a_token_opens_nothing_else(path: str, join: Join, browser: Browser) -> None:
    token = create(join())

    assert call(browser, token, path).status_code == 401


def test_a_wrong_expired_or_revoked_token_is_refused(
    join: Join, browser: Browser, db: Session
) -> None:
    ada = join()
    token = create(ada)
    wrong = call(browser, "culinary_wrong", "/recipes")
    assert (wrong.status_code, error_code(wrong)) == (401, "token_invalid")

    db.execute(text("UPDATE api_tokens SET expires_at = now() - interval '1 second'"))
    db.commit()
    assert call(browser, token, "/recipes").status_code == 401

    other = create(ada)
    assert call(browser, other, "/recipes").status_code == 200
    for item in ada.get("/me/tokens").json()["items"]:
        assert ada.delete(f"/me/tokens/{item['id']}").status_code == 204
    assert call(browser, other, "/recipes").status_code == 401


def test_a_new_password_revokes_every_token(join: Join, browser: Browser, mailbox: Mailbox) -> None:
    token = create(join())
    browser.post("/auth/recover", {"email": "ada@example.com"})

    link = mailbox.link_token()
    browser.post("/auth/reset", {"token": link, "password": "another long password"})

    assert call(browser, token, "/recipes").status_code == 401


def test_tokens_belong_to_one_person(join: Join) -> None:
    ada, eve = join("ada"), join("eve")
    create(ada)
    (item,) = ada.get("/me/tokens").json()["items"]

    assert eve.get("/me/tokens").json()["items"] == []
    assert eve.delete(f"/me/tokens/{item['id']}").status_code == 404
    assert len(ada.get("/me/tokens").json()["items"]) == 1


@pytest.mark.parametrize(
    "change", [{"scopes": []}, {"scopes": ["admin"]}, {"days": 4000}, {"name": " "}]
)
def test_an_unreasonable_token_is_refused(change: dict[str, Any], join: Join) -> None:
    body = {"name": "x", "scopes": [READ], "days": 30} | change

    assert join().post("/me/tokens", body).status_code == 422


def test_the_number_of_tokens_and_of_calls_is_limited(join: Join, browser: Browser) -> None:
    ada = join()
    token = create(ada)
    for _ in range(9):
        create(ada)

    refused = ada.post("/me/tokens", {"name": "x", "scopes": [READ], "days": 7})
    codes = [call(browser, token, "/recipes").status_code for _ in range(61)]

    assert (refused.status_code, error_code(refused)) == (409, "too_many_tokens")
    assert codes == [200] * 60 + [429]
