"""Codes that change every 30 seconds (TOTP, RFC 6238), as authenticator applications show."""

import base64
import hashlib
import hmac
from urllib.parse import quote

ISSUER = "Culinary Atlas"
SECONDS = 30
# A clock can be one step early or late.
DRIFT = 1


def code_at(secret: bytes, step: int) -> str:
    """Return the six digits of one period."""
    # SHA-1 is the only choice that every application knows. In an HMAC it stays safe.
    digest = hmac.new(secret, step.to_bytes(8), hashlib.sha1).digest()
    start = digest[-1] & 0x0F
    number = int.from_bytes(digest[start : start + 4]) & 0x7FFFFFFF
    return f"{number % 1_000_000:06}"


def find_step(secret: bytes, code: str, now: float, after: int) -> int | None:
    """Return the period of a code, unless it is wrong, too old, or already used."""
    current = int(now) // SECONDS
    for step in range(current - DRIFT, current + DRIFT + 1):
        if step > after and hmac.compare_digest(code_at(secret, step).encode(), code.encode()):
            return step
    return None


def readable(secret: bytes) -> str:
    """Return the secret as a person can type it."""
    return base64.b32encode(secret).decode()


def setup_address(secret: bytes, email: str) -> str:
    """Return the address that a QR code holds."""
    issuer = quote(ISSUER)
    return f"otpauth://totp/{issuer}:{quote(email)}?secret={readable(secret)}&issuer={issuer}"
