"""Send emails through SMTP."""

import smtplib
from collections.abc import Callable
from email.message import EmailMessage

from app.core.config import Settings

SendMail = Callable[[EmailMessage], None]


def create_mailer(settings: Settings) -> SendMail:
    """Return a function that sends one message, and raises when it cannot."""

    def send(message: EmailMessage) -> None:
        message["From"] = settings.mail_from
        with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=10) as server:
            server.send_message(message)

    return send
