"""Passwords and random tokens."""

import hashlib
import hmac
import secrets
from threading import BoundedSemaphore

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

# Argon2id with the parameters of RFC 9106 that the library ships. Each call needs 64 MiB,
# so only a few run together: a burst of sign-ins must not exhaust the memory.
_hasher = PasswordHasher()
_slots = BoundedSemaphore(4)


def hash_password(password: str) -> str:
    """Return a salted hash that holds its own parameters."""
    with _slots:
        return _hasher.hash(password)


_UNKNOWN_ACCOUNT = _hasher.hash(secrets.token_urlsafe())


def password_matches(password: str, password_hash: str | None) -> bool:
    """Compare. An unknown account takes the same time as a wrong password."""
    with _slots:
        try:
            matches = _hasher.verify(password_hash or _UNKNOWN_ACCOUNT, password)
        except (VerificationError, InvalidHashError):
            return False
    return matches and password_hash is not None


def new_token() -> str:
    """Return 256 random bits, safe in a link and in a cookie."""
    return secrets.token_urlsafe(32)


def hash_token(token: str) -> bytes:
    """Tokens are random, so a fast hash is enough to make a stolen table useless."""
    return hashlib.sha256(token.encode()).digest()


def csrf_token(session_token: str) -> str:
    """Derive the token that proves a request comes from our own pages."""
    return hmac.new(session_token.encode(), b"csrf", hashlib.sha256).hexdigest()


def csrf_matches(session_token: str, submitted: str) -> bool:
    """Compare in constant time."""
    return hmac.compare_digest(csrf_token(session_token).encode(), submitted.encode())
