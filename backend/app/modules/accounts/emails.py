"""Emails about accounts, sent by the worker.

The worker creates the link token itself. A token therefore never waits in the outbox,
and an unknown address costs the API exactly the same work as a known one.
"""

from collections.abc import Callable
from email.message import EmailMessage
from typing import Any

from sqlalchemy import select

from app.infrastructure.orm import SessionFactory
from app.modules.accounts.email_tokens import replace_email_token
from app.modules.accounts.models import TokenPurpose, User

VERIFY = "accounts.send_verification"
RECOVER = "accounts.send_recovery"

VERIFY_TEXT = """Hello {name},

Confirm your address to start using Culinary Atlas:

{link}

The link works once, for two days. If you did not ask for an account, ignore this email.
"""

RECOVER_TEXT = """Hello {name},

Choose a new password for Culinary Atlas:

{link}

The link works once, for one hour. If you did not ask for it, ignore this email: your
password stays the same.
"""


class AccountEmails:
    """Handlers for the outbox."""

    def __init__(
        self, base_url: str, factory: SessionFactory, send: Callable[[EmailMessage], None]
    ) -> None:
        self._base_url = base_url
        self._factory = factory
        self._send = send

    def handlers(self) -> dict[str, Callable[[dict[str, Any]], None]]:
        """Map each kind of work to its method."""
        return {VERIFY: self.send_verification, RECOVER: self.send_recovery}

    def send_verification(self, payload: dict[str, Any]) -> None:
        """Send a verification link, unless the address is unknown or already verified."""
        self._send_link(
            payload["email"],
            TokenPurpose.VERIFY,
            "/verify-email",
            "Confirm your address",
            VERIFY_TEXT,
        )

    def send_recovery(self, payload: dict[str, Any]) -> None:
        """Send a recovery link, unless the address is unknown."""
        self._send_link(
            payload["email"],
            TokenPurpose.RECOVER,
            "/reset-password",
            "Choose a new password",
            RECOVER_TEXT,
        )

    def _send_link(
        self, email: str, purpose: TokenPurpose, path: str, subject: str, text: str
    ) -> None:
        with self._factory.begin() as db:
            user = db.scalar(select(User).where(User.email == email, User.status == "active"))
            if user is None or (purpose is TokenPurpose.VERIFY and user.email_verified_at):
                return
            name = user.profile.display_name
            token = replace_email_token(db, user.id, purpose)
        message = EmailMessage()
        message["To"] = email
        message["Subject"] = subject
        # After the #, so that the token never reaches the logs of a web server.
        message.set_content(text.format(name=name, link=f"{self._base_url}{path}#token={token}"))
        self._send(message)
