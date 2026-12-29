"""What the handlers need: a transaction, the current person, the rate limits."""

import logging
from collections.abc import Iterator
from typing import Annotated

from fastapi import Cookie, Depends, Header, Request
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.errors import ApiError
from app.infrastructure.rate_limit import RateLimiter
from app.infrastructure.storage import FileStore
from app.modules.accounts.models import Role, User
from app.modules.accounts.secrets import csrf_matches
from app.modules.accounts.service import find_session_user
from app.modules.outbox.service import HAS_WORK

logger = logging.getLogger(__name__)

SESSION_COOKIE = "session"
_SAFE_METHODS = {"GET", "HEAD", "OPTIONS"}


def _get_settings(request: Request) -> Settings:
    settings: Settings = request.app.state.settings
    return settings


def _get_limiter(request: Request) -> RateLimiter:
    limiter: RateLimiter = request.app.state.rate_limiter
    return limiter


def _get_store(request: Request) -> FileStore:
    store: FileStore = request.app.state.store
    return store


def _get_db(request: Request) -> Iterator[Session]:
    with request.app.state.session_factory() as db:
        with db.begin():
            yield db
        if db.info.get(HAS_WORK):
            _wake_worker(request)


def _wake_worker(request: Request) -> None:
    # Only a shortcut: the worker also looks at the outbox by itself every few seconds.
    try:
        request.app.state.wake_worker()
    except Exception as error:
        logger.warning("The worker could not be woken (%s)", type(error).__name__)


AppSettings = Annotated[Settings, Depends(_get_settings)]
Limiter = Annotated[RateLimiter, Depends(_get_limiter)]
Store = Annotated[FileStore, Depends(_get_store)]
# "function": the transaction is committed before the answer leaves, never after.
Db = Annotated[Session, Depends(_get_db, scope="function")]
SessionToken = Annotated[str | None, Cookie(alias=SESSION_COOKIE, include_in_schema=False)]


def check_origin(request: Request, settings: AppSettings) -> None:
    """Refuse a change that a page of another site asks for, even before sign-in."""
    origin = request.headers.get("origin")
    if request.method not in _SAFE_METHODS and origin and origin != settings.app_base_url:
        raise ApiError(403, "origin_invalid", "This request comes from another site.")


def hold_back(user: User, settings: Settings) -> None:
    """Take the powers of an administrator who has not set up the second factor yet."""
    missing = user.role == Role.ADMINISTRATOR and not user.has_second_factor
    user.held_back = missing and settings.admin_second_factor


def get_visitor(db: Db, settings: AppSettings, session: SessionToken = None) -> User | None:
    """Return the signed-in person, or nothing."""
    user = find_session_user(db, session) if session else None
    if user:
        hold_back(user, settings)
    return user


Visitor = Annotated[User | None, Depends(get_visitor)]


def require_user(
    request: Request,
    visitor: Visitor,
    session: SessionToken = None,
    x_csrf_token: Annotated[str, Header(include_in_schema=False)] = "",
) -> User:
    """Return the signed-in person. A change also needs the CSRF token of the session."""
    if visitor is None or session is None:
        raise ApiError(401, "unauthorized", "Sign in first.")
    if request.method not in _SAFE_METHODS and not csrf_matches(session, x_csrf_token):
        raise ApiError(403, "csrf_invalid", "Reload the page and try again.")
    return visitor


CurrentUser = Annotated[User, Depends(require_user)]


def require_administrator(user: CurrentUser) -> User:
    """Return the signed-in administrator."""
    if user.role != Role.ADMINISTRATOR:
        raise ApiError(403, "forbidden", "Only an administrator can do this.")
    if not user.is_administrator:
        raise ApiError(403, "second_factor_required", "Turn the second factor on first.")
    return user


Administrator = Annotated[User, Depends(require_administrator)]


# The secret of a link stands after its "#": the address that is logged never holds it.
LinkSecret = Annotated[str, Header(alias="X-Link-Secret", min_length=20, max_length=100)]


def client_address(request: Request) -> str:
    """Return the address of the visitor, as reported by our own web server."""
    return request.client.host if request.client else "unknown"
