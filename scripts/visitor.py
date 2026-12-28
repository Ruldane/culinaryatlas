"""A person with a browser, for the rehearsal: cookies, encryption and the sign-in."""

import http.client
import json
import re
import ssl
import struct
import time
import zlib
from collections.abc import Callable
from http.cookies import SimpleCookie
from typing import Any

PORT = 8543
SITE = f"https://localhost:{PORT}"
MAIL_PORT = 8545


def wait_for[T](what: str, look: Callable[[], T | None], seconds: int = 60) -> T:
    """Ask again until there is an answer."""
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if found := look():
            return found
        time.sleep(1)
    raise SystemExit(f"FAIL {what}: nothing after {seconds} seconds")


def picture() -> bytes:
    """Draw a small PNG with stripes."""

    def chunk(kind: bytes, data: bytes) -> bytes:
        return (
            struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
        )

    rows = b"".join(b"\0" + bytes([y % 256, 120, 90]) * 300 for y in range(300))
    header = struct.pack(">IIBBBBB", 300, 300, 8, 2, 0, 0, 0)
    body = chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b"")
    return b"\x89PNG\r\n\x1a\n" + body


def _mailbox(path: str) -> Any:  # noqa: ANN401
    connection = http.client.HTTPConnection("127.0.0.1", MAIL_PORT, timeout=10)
    connection.request("GET", f"/api/v1/{path}")
    return json.load(connection.getresponse())


def read_mail(address: str, subject: str) -> str | None:
    """Return the text of an email that the site sent."""
    for message in _mailbox("messages")["messages"]:
        if message["To"][0]["Address"] == address and subject in message["Subject"].lower():
            return str(_mailbox(f"message/{message['ID']}")["Text"])
    return None


class Answer:
    """What came back."""

    def __init__(self, response: http.client.HTTPResponse) -> None:
        self.status = response.status
        self.headers = {name.lower(): value for name, value in response.getheaders()}
        self.cookies = response.headers.get_all("Set-Cookie") or []
        self.body = response.read()

    def json(self) -> Any:  # noqa: ANN401
        """Read the body."""
        return json.loads(self.body)


class Person:
    """One browser. It trusts the certificate that the site made for itself, and no other."""

    def __init__(self, trust: ssl.SSLContext, name: str = "") -> None:
        self._trust = trust
        self._headers = {"Origin": SITE}
        self.name, self.email = name, f"{name}@people.example"

    def ask(self, method: str, path: str, body: object = None, **headers: str) -> Answer:
        """Send one request. Bytes go as they are, anything else as JSON."""
        connection = http.client.HTTPSConnection("localhost", PORT, context=self._trust, timeout=60)
        sent = body if isinstance(body, bytes) or body is None else json.dumps(body).encode()
        kind = "application/octet-stream" if isinstance(body, bytes) else "application/json"
        named = {name.replace("_", "-"): value for name, value in headers.items()}
        try:
            connection.request(method, path, sent, self._headers | {"Content-Type": kind} | named)
            answer = Answer(connection.getresponse())
        finally:
            connection.close()
        for line in answer.cookies:
            for name, cookie in SimpleCookie(line).items():
                self._headers["Cookie"] = f"{name}={cookie.value}"
        return answer

    def do(self, method: str, path: str, body: object = None) -> Answer:
        """Send one request that must succeed."""
        answer = self.ask(method, path, body)
        if answer.status >= 400:
            raise SystemExit(f"FAIL {method} {path}: {answer.status} {answer.body!r}")
        return answer

    def register(self, invitation: str, password: str) -> None:
        """Open an account, follow the link of the email, and sign in."""
        form = {"invitation": invitation, "email": self.email, "password": password}
        form |= {"handle": self.name, "display_name": self.name.title()}
        self.do("POST", "/api/v1/auth/register", form)
        text = wait_for("the email", lambda: read_mail(self.email, "confirm"))
        token = re.search(r"token=([\w-]+)", text)
        self.do("POST", "/api/v1/auth/verify", {"token": token[1] if token else ""})
        self.sign_in(password)

    def sign_in(self, password: str) -> Answer:
        """Sign in, and remember what the next requests must prove."""
        form = {"email": self.email, "password": password}
        answer = self.ask("POST", "/api/v1/auth/login", form)
        if answer.status == 200:
            self._headers["X-CSRF-Token"] = answer.json()["csrf_token"]
        return answer
