"""F01: sign-in, sign-out, session lifetime and protection against forged requests."""

from collections.abc import Callable
from typing import Any

import pytest
from sqlalchemy import text
from sqlalchemy.orm import Session

from tests.features.accounts.conftest import PASSWORD, Join
from tests.features.browser import Browser, error_code

Scalar = Callable[..., Any]


def test_visitor_has_no_session(browser: Browser) -> None:
    assert browser.get("/auth/session").json() == {"user": None, "csrf_token": None}
    assert browser.get("/me").status_code == 401


def test_the_session_survives_a_reload_and_ends_at_sign_out(join: Join) -> None:
    ada = join("ada")
    session = ada.get("/auth/session").json()
    assert session["user"]["handle"] == "ada"
    assert session["csrf_token"] == ada.headers["X-CSRF-Token"]
    stolen = dict(ada.client.cookies)

    assert ada.post("/auth/logout").status_code == 204

    assert ada.get("/auth/session").json()["user"] is None
    ada.client.cookies.update(stolen)
    assert ada.get("/me").status_code == 401


def test_the_cookie_is_out_of_reach_of_scripts_and_only_its_hash_is_stored(
    join: Join, scalar: Scalar
) -> None:
    ada = join("ada")
    cookie = ada.sign_in("ada@example.com", PASSWORD).headers["set-cookie"]

    assert "HttpOnly" in cookie
    assert "SameSite=lax" in cookie
    token = ada.client.cookies["session"]
    assert token not in scalar("SELECT json_agg(s)::text FROM sessions s")


@pytest.mark.parametrize(
    "change",
    [
        "UPDATE sessions SET expires_at = now() - interval '1 second'",
        "UPDATE users SET status = 'disabled'",
    ],
)
def test_an_expired_session_or_a_disabled_account_is_signed_out(
    join: Join, db: Session, change: str
) -> None:
    ada = join("ada")
    db.execute(text(change))
    db.commit()

    assert ada.get("/me").status_code == 401


def test_a_wrong_password_and_an_unknown_address_get_the_same_answer(
    join: Join, browser: Browser
) -> None:
    join("ada")

    wrong = browser.sign_in("ada@example.com", "not the password")
    unknown = browser.sign_in("nobody@example.com", "not the password")

    assert wrong.status_code == unknown.status_code == 401
    assert error_code(wrong) == error_code(unknown) == "credentials_invalid"
    assert wrong.json()["error"]["message"] == unknown.json()["error"]["message"]


def test_repeated_attempts_on_one_account_are_slowed_down(browser: Browser) -> None:
    codes = [browser.sign_in("ada@example.com", "guess guess").status_code for _ in range(11)]

    assert codes[:10] == [401] * 10
    assert codes[10] == 429
    blocked = browser.sign_in("ada@example.com", "guess guess")
    assert 0 < int(blocked.headers["retry-after"]) <= 900
    assert browser.sign_in("bob@example.com", "guess guess").status_code == 401


@pytest.mark.parametrize("token", [None, "", "wrong"])
def test_a_change_needs_the_csrf_token(join: Join, token: str | None) -> None:
    ada = join("ada")
    del ada.headers["X-CSRF-Token"]
    headers = {} if token is None else {"X-CSRF-Token": token}

    response = ada.patch("/me", {"display_name": "Forged"}, headers=headers)

    assert response.status_code == 403
    assert error_code(response) == "csrf_invalid"
    assert ada.get("/me").json()["display_name"] == "Ada"


def test_a_form_on_another_site_cannot_sign_anyone_in(join: Join, browser: Browser) -> None:
    join("ada")
    browser.headers["Origin"] = "https://evil.example"

    response = browser.sign_in("ada@example.com", PASSWORD)

    assert response.status_code == 403
    assert error_code(response) == "origin_invalid"
