"""F01: account recovery."""

from sqlalchemy import text
from sqlalchemy.orm import Session

from tests.features.accounts.conftest import PASSWORD, Join
from tests.features.browser import Browser, error_code
from tests.features.mailbox import Mailbox

NEW_PASSWORD = "a brand new password"  # noqa: S105


def test_recovery_changes_the_password_and_ends_every_session(
    join: Join, browser: Browser, mailbox: Mailbox
) -> None:
    ada = join("ada")
    assert browser.post("/auth/recover", {"email": "Ada@example.com"}).status_code == 202
    token = mailbox.link_token()

    reset = {"token": token, "password": NEW_PASSWORD}
    assert browser.post("/auth/reset", reset).status_code == 204

    assert ada.get("/me").status_code == 401
    assert browser.sign_in("ada@example.com", PASSWORD).status_code == 401
    assert browser.sign_in("ada@example.com", NEW_PASSWORD).status_code == 200
    assert browser.post("/auth/reset", reset).status_code == 400


def test_recovery_says_nothing_about_an_unknown_address(
    join: Join, browser: Browser, mailbox: Mailbox
) -> None:
    join("ada")

    known = browser.post("/auth/recover", {"email": "ada@example.com"})
    unknown = browser.post("/auth/recover", {"email": "nobody@example.com"})

    assert known.status_code == unknown.status_code == 202
    assert known.content == unknown.content
    assert [message["To"] for message in mailbox.deliver()] == ["ada@example.com"]


def test_an_expired_or_repurposed_link_is_refused(
    join: Join, browser: Browser, mailbox: Mailbox, db: Session
) -> None:
    join("ada")
    browser.post("/auth/recover", {"email": "ada@example.com"})
    token = mailbox.link_token()

    # A recovery link is not a verification link.
    assert browser.post("/auth/verify", {"token": token}).status_code == 400

    db.execute(text("UPDATE email_tokens SET expires_at = now() - interval '1 second'"))
    db.commit()
    response = browser.post("/auth/reset", {"token": token, "password": NEW_PASSWORD})
    assert response.status_code == 400
    assert error_code(response) == "link_invalid"


def test_recovery_requests_are_limited_per_address(browser: Browser) -> None:
    codes = [
        browser.post("/auth/recover", {"email": "ada@example.com"}).status_code for _ in range(6)
    ]

    assert codes == [202] * 5 + [429]
