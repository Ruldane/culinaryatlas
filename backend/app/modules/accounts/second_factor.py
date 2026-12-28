"""The second proof of a sign-in: a code from the phone of the person."""

import base64
import hashlib
import secrets
from time import time

from cryptography.fernet import Fernet
from pydantic import SecretStr
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.core.errors import ApiError
from app.modules.accounts.models import SecondFactor, User, UserSession
from app.modules.accounts.one_time_codes import find_step
from app.modules.accounts.secrets import hash_token

RECOVERY_CODES = 10
SECRET_BYTES = 20


def _box(key: SecretStr) -> Fernet:
    """Unlike a password, this secret must be read again, so it is encrypted and not hashed."""
    digest = hashlib.sha256(b"second-factor:" + key.get_secret_value().encode()).digest()
    return Fernet(base64.urlsafe_b64encode(digest))


def start(db: Session, user: User, key: SecretStr) -> bytes:
    """Prepare a new secret. It protects nothing until a first code confirms it."""
    if user.has_second_factor:
        raise ApiError(409, "second_factor_on", "Turn the second factor off first.")
    secret = secrets.token_bytes(SECRET_BYTES)
    db.merge(
        SecondFactor(
            user_id=user.id, secret=_box(key).encrypt(secret), last_step=0, recovery_hashes=[]
        )
    )
    return secret


def confirm(db: Session, user: User, code: str, key: SecretStr, session_token: str) -> list[str]:
    """Turn it on, and return the recovery codes, which are never readable again."""
    factor = _hold(db, user)
    if factor is None or factor.confirmed:
        raise ApiError(409, "second_factor_not_started", "Start again.")
    _use_code(factor, code, key)
    codes = [_new_recovery_code() for _ in range(RECOVERY_CODES)]
    factor.recovery_hashes = [hash_token(_plain(code)) for code in codes]
    factor.confirmed = True
    # A session opened with the password alone, perhaps by someone else, ends here.
    others = UserSession.token_hash != hash_token(session_token)
    db.execute(delete(UserSession).where(UserSession.user_id == user.id, others))
    return codes


def check(db: Session, user: User, code: str, key: SecretStr) -> None:
    """Accept a code of the phone, or a recovery code, once each."""
    factor = _hold(db, user)
    if factor is None:
        return
    used = hash_token(_plain(code))
    if used in factor.recovery_hashes:
        factor.recovery_hashes = [kept for kept in factor.recovery_hashes if kept != used]
        return
    _use_code(factor, code, key)


def remove(db: Session, user: User) -> None:
    """Turn it off."""
    db.execute(delete(SecondFactor).where(SecondFactor.user_id == user.id))
    db.expire(user, ["second_factor"])


def _hold(db: Session, user: User) -> SecondFactor | None:
    """Locked, so that two sign-ins together cannot use the same code."""
    query = select(SecondFactor).where(SecondFactor.user_id == user.id).with_for_update()
    return db.scalar(query.execution_options(populate_existing=True))


def _use_code(factor: SecondFactor, code: str, key: SecretStr) -> None:
    secret = _box(key).decrypt(factor.secret)
    step = find_step(secret, code.replace(" ", ""), time(), after=factor.last_step)
    if step is None:
        raise ApiError(401, "code_invalid", "This code is wrong or was already used.")
    factor.last_step = step


def _new_recovery_code() -> str:
    """80 random bits, in four groups that a person can copy."""
    letters = base64.b32encode(secrets.token_bytes(10)).decode().lower()
    return "-".join(letters[start : start + 4] for start in range(0, 16, 4))


def _plain(code: str) -> str:
    return code.lower().replace("-", "").replace(" ", "")
