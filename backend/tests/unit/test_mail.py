"""Emails leave through an encrypted connection, with the account of the site."""

from email.message import EmailMessage
from typing import Any

import pytest

from app.core.config import Settings
from app.infrastructure import mail


class FakeServer:
    """Remembers what was asked, in order."""

    calls: list[Any]

    def __init__(self, host: str, port: int, **options: object) -> None:
        type(self).calls = [("open", host, port, "context" in options)]

    def __enter__(self) -> "FakeServer":
        return self

    def __exit__(self, *_: object) -> None:
        self.calls.append("close")

    def starttls(self, *, context: object) -> None:
        self.calls.append(("starttls", context is not None))

    def login(self, user: str, password: str) -> None:
        self.calls.append(("login", user, password))

    def send_message(self, message: EmailMessage) -> None:
        self.calls.append(("send", message["From"]))


def send(settings: Settings, monkeypatch: pytest.MonkeyPatch, **changes: object) -> list[Any]:
    monkeypatch.setattr(mail.smtplib, "SMTP", FakeServer)
    monkeypatch.setattr(mail.smtplib, "SMTP_SSL", FakeServer)
    chosen = settings.model_copy(update={"smtp_host": "mail", "smtp_port": 7} | changes)
    mail.create_mailer(chosen)(EmailMessage())
    return FakeServer.calls


def test_a_local_catcher_needs_nothing(
    offline_settings: Settings, monkeypatch: pytest.MonkeyPatch
) -> None:
    calls = send(offline_settings, monkeypatch)

    assert calls == [("open", "mail", 7, False), ("send", offline_settings.mail_from), "close"]


def test_the_password_only_travels_after_the_encryption(
    offline_settings: Settings, monkeypatch: pytest.MonkeyPatch
) -> None:
    account = Settings.model_validate(
        offline_settings.model_dump()
        | {"smtp_user": "site", "smtp_password": "not a real one", "smtp_security": "starttls"}
    )
    changes = account.model_dump(include={"smtp_user", "smtp_password", "smtp_security"})

    calls = send(offline_settings, monkeypatch, **changes)

    assert calls[:3] == [
        ("open", "mail", 7, False),
        ("starttls", True),
        ("login", "site", "not a real one"),
    ]


def test_some_servers_are_encrypted_from_the_start(
    offline_settings: Settings, monkeypatch: pytest.MonkeyPatch
) -> None:
    assert send(offline_settings, monkeypatch, smtp_security="tls")[0] == ("open", "mail", 7, True)
