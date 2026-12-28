"""F01: registration by invitation, and verification of the address."""

from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from typing import Any

import pytest

from tests.features.browser import Browser, error_code
from tests.features.mailbox import Mailbox
from tests.features.people import PASSWORD, Invite

Form = Callable[..., dict[str, str]]
Scalar = Callable[..., Any]


def test_invited_person_registers_verifies_and_signs_in(
    browser: Browser, form: Form, mailbox: Mailbox
) -> None:
    assert browser.post("/auth/register", form("ada")).status_code == 201

    early = browser.sign_in("ada@example.com", PASSWORD)
    assert early.status_code == 403
    assert error_code(early) == "email_not_verified"

    assert browser.post("/auth/verify", {"token": mailbox.link_token()}).status_code == 204
    response = browser.sign_in("  ADA@Example.com ", PASSWORD)
    assert response.status_code == 200
    assert response.json()["user"] == {
        "email": "ada@example.com",
        "handle": "ada",
        "display_name": "Ada",
        "biography": "",
        "role": "member",
        "second_factor": False,
        "needs_second_factor": False,
    }


def test_the_password_and_the_tokens_are_never_stored_in_clear(
    browser: Browser, form: Form, invite: Invite, scalar: Scalar
) -> None:
    token = invite()
    browser.post("/auth/register", form("ada", invitation=token))

    assert scalar("SELECT password_hash FROM users").startswith("$argon2id$")
    everything = scalar(
        "SELECT (SELECT json_agg(i)::text FROM invitations i)"
        " || (SELECT json_agg(o)::text FROM outbox o)"
    )
    assert token not in everything


@pytest.mark.parametrize("invitation", ["", "made-up", "x" * 500])
def test_nobody_registers_without_a_valid_invitation(
    browser: Browser, form: Form, scalar: Scalar, invitation: str
) -> None:
    response = browser.post("/auth/register", form("eve") | {"invitation": invitation})

    assert response.status_code in {403, 422}
    assert scalar("SELECT count(*) FROM users") == 0


def test_an_expired_invitation_is_refused(browser: Browser, form: Form, db: Any) -> None:  # noqa: ANN401
    from sqlalchemy import text

    values = form("ada")
    db.execute(text("UPDATE invitations SET expires_at = now() - interval '1 second'"))
    db.commit()

    response = browser.post("/auth/register", values)

    assert response.status_code == 403
    assert error_code(response) == "invitation_invalid"


def test_an_invitation_works_once_even_when_two_people_use_it_together(
    new_browser: Callable[[], Browser], form: Form, invite: Invite, scalar: Scalar
) -> None:
    token = invite()
    forms = [form(handle, invitation=token) for handle in ("ada", "bob", "cleo")]

    with ThreadPoolExecutor(3) as pool:
        responses = list(pool.map(lambda f: new_browser().post("/auth/register", f), forms))

    assert sorted(response.status_code for response in responses) == [201, 403, 403]
    assert scalar("SELECT count(*) FROM users") == 1


@pytest.mark.parametrize(
    ("changes", "code"),
    [
        ({"email": "ADA@example.com", "handle": "other"}, "email_taken"),
        ({"email": "other@example.com", "handle": "Ada"}, "handle_taken"),
    ],
)
def test_a_duplicate_is_refused_and_does_not_burn_the_invitation(
    browser: Browser, form: Form, invite: Invite, changes: dict[str, str], code: str
) -> None:
    browser.post("/auth/register", form("ada"))
    token = invite()

    response = browser.post("/auth/register", form("ada", invitation=token) | changes)

    assert response.status_code == 409
    assert error_code(response) == code
    assert browser.post("/auth/register", form("bob", invitation=token)).status_code == 201


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("email", "not-an-address"),
        ("password", "short"),
        ("password", "aaaaaaaaaaaaaaaa"),
        ("password", "x" * 129),
        ("handle", "a"),
        ("handle", "no spaces"),
        ("handle", "admin"),
        ("display_name", "   "),
    ],
)
def test_an_invalid_field_is_named(browser: Browser, form: Form, field: str, value: str) -> None:
    response = browser.post("/auth/register", form("ada") | {field: value})

    assert response.status_code == 422
    assert response.json()["error"]["fields"] == [f"body.{field}"]
    assert PASSWORD not in response.text


def test_a_verification_link_works_once(browser: Browser, form: Form, mailbox: Mailbox) -> None:
    browser.post("/auth/register", form("ada"))
    token = mailbox.link_token()
    assert browser.post("/auth/verify", {"token": token}).status_code == 204

    again = browser.post("/auth/verify", {"token": token})

    assert again.status_code == 400
    assert error_code(again) == "link_invalid"


def test_a_new_verification_link_replaces_the_previous_one(
    browser: Browser, form: Form, mailbox: Mailbox
) -> None:
    browser.post("/auth/register", form("ada"))
    old = mailbox.link_token()
    assert browser.post("/auth/verification", {"email": "ada@example.com"}).status_code == 202
    new = mailbox.link_token()

    assert browser.post("/auth/verify", {"token": old}).status_code == 400
    assert browser.post("/auth/verify", {"token": new}).status_code == 204


def test_asking_for_a_new_link_says_nothing_about_the_address(
    browser: Browser, mailbox: Mailbox
) -> None:
    assert browser.post("/auth/verification", {"email": "nobody@example.com"}).status_code == 202
    assert mailbox.deliver() == []
