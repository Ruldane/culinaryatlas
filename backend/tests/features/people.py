"""People with an account. The fixtures are imported by conftest.py."""

from collections.abc import Callable

import pytest
from sqlalchemy.orm import Session, sessionmaker

from app.modules.accounts.invitations import create_invitation
from app.modules.accounts.models import Role
from tests.features.browser import Browser
from tests.features.mailbox import Mailbox

PASSWORD = "correct horse battery"  # noqa: S105

Invite = Callable[..., str]
Join = Callable[..., Browser]


@pytest.fixture
def invite(factory: sessionmaker[Session]) -> Invite:
    """Create an invitation and return its token."""

    def create(role: Role = Role.MEMBER) -> str:
        with factory.begin() as db:
            return create_invitation(db, role=role, created_by=None)

    return create


@pytest.fixture
def form(invite: Invite) -> Callable[..., dict[str, str]]:
    """A valid registration form."""

    def fill(handle: str = "ada", **changes: str) -> dict[str, str]:
        values = {
            "email": f"{handle}@example.com",
            "password": PASSWORD,
            "handle": handle,
            "display_name": handle.title(),
        }
        return values | {"invitation": changes.pop("invitation", None) or invite()} | changes

    return fill


@pytest.fixture
def join(
    new_browser: Callable[[], Browser],
    form: Callable[..., dict[str, str]],
    invite: Invite,
    mailbox: Mailbox,
) -> Join:
    """Register, verify the address and sign in."""

    def run(handle: str = "ada", role: Role = Role.MEMBER) -> Browser:
        browser = new_browser()
        response = browser.post("/auth/register", form(handle, invitation=invite(role)))
        assert response.status_code == 201, response.text
        assert browser.post("/auth/verify", {"token": mailbox.link_token()}).status_code == 204
        assert browser.sign_in(f"{handle}@example.com", PASSWORD).status_code == 200
        return browser

    return run
