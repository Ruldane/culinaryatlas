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
DELETED = "accounts.send_goodbye"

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

DELETED_TEXT = """Hello {name},

Your account on Culinary Atlas is deleted, with your recipes, comments and messages.

If you did not ask for it, answer this email as soon as you can.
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
        return {
            VERIFY: self.send_verification,
            RECOVER: self.send_recovery,
            DELETED: self.send_goodbye,
        }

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

    def send_goodbye(self, payload: dict[str, Any]) -> None:
        """Tell the person, in case someone else asked for it. The account is already gone."""
        text = DELETED_TEXT.format(name=payload["name"])
        self._send_text(payload["email"], "Your account is deleted", text)

    def _send_text(self, to: str, subject: str, text: str) -> None:
        message = EmailMessage()
        message["To"] = to
        message["Subject"] = subject
        message.set_content(text)
        self._send(message)

    def _send_link(
        self, email: str, purpose: TokenPurpose, path: str, subject: str, text: str
    ) -> None:
        with self._factory.begin() as db:
            user = db.scalar(select(User).where(User.email == email, User.status == "active"))
            if user is None or (purpose is TokenPurpose.VERIFY and user.email_verified_at):
                return
            name = user.profile.display_name
            token = replace_email_token(db, user.id, purpose)
        # After the #, so that the token never reaches the logs of a web server.
        link = f"{self._base_url}{path}#token={token}"
        self._send_text(email, subject, text.format(name=name, link=link))
