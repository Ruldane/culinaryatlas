"""Send emails through SMTP."""

import smtplib
import ssl
from collections.abc import Callable
from email.message import EmailMessage

from app.core.config import Settings

SendMail = Callable[[EmailMessage], None]


def create_mailer(settings: Settings) -> SendMail:
    """Return a function that sends one message, and raises when it cannot."""

    def send(message: EmailMessage) -> None:
        message["From"] = settings.mail_from
        with _connect(settings) as server:
            if settings.smtp_user:
                server.login(settings.smtp_user, settings.smtp_password.get_secret_value())
            server.send_message(message)

    return send


def _connect(settings: Settings) -> smtplib.SMTP:
    """Open the connection. The certificate of the server is checked."""
    address = settings.smtp_host, settings.smtp_port
    if settings.smtp_security == "tls":
        return smtplib.SMTP_SSL(*address, timeout=10, context=ssl.create_default_context())
    server = smtplib.SMTP(*address, timeout=10)
    if settings.smtp_security == "starttls":
        server.starttls(context=ssl.create_default_context())
    return server
