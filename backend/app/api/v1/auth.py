"""Registration, sessions and recovery."""

from fastapi import APIRouter, Request, Response

from app.api.v1.dependencies import (
    SESSION_COOKIE,
    AppSettings,
    CurrentUser,
    Db,
    Limiter,
    SessionToken,
    Visitor,
    client_address,
    hold_back,
)
from app.core.config import Settings
from app.infrastructure.rate_limit import RateLimiter
from app.modules.accounts import service
from app.modules.accounts.models import User
from app.modules.accounts.schemas import (
    Credentials,
    EmailRequest,
    LinkToken,
    Me,
    PasswordReset,
    Registration,
    SessionState,
)
from app.modules.accounts.secrets import csrf_token

router = APIRouter(prefix="/auth", tags=["accounts"])

QUARTER = 15 * 60
HOUR = 60 * 60


def describe(user: User) -> Me:
    """Return the own account of a person."""
    profile = user.profile
    return Me.model_validate(
        {
            "email": user.email,
            "role": user.role,
            "second_factor": user.has_second_factor,
            "needs_second_factor": user.held_back,
            "handle": profile.handle,
            "display_name": profile.display_name,
            "biography": profile.biography,
        }
    )


def forget_session(response: Response, settings: Settings) -> None:
    """Remove the cookie of this browser."""
    response.delete_cookie(
        SESSION_COOKIE, httponly=True, samesite="lax", secure=settings.uses_https
    )


def _limit_email(limiter: RateLimiter, request: Request, email: str) -> None:
    limiter.hit("email-address", client_address(request), 20, HOUR)
    limiter.hit("email", email, 5, HOUR)


@router.get("/session", operation_id="getSession")
def get_session(visitor: Visitor, session: SessionToken = None) -> SessionState:
    """Tell who is signed in. A visitor without account gets an empty answer, not an error."""
    if visitor is None or session is None:
        return SessionState(user=None, csrf_token=None)
    return SessionState(user=describe(visitor), csrf_token=csrf_token(session))


@router.post("/register", operation_id="register", status_code=201)
def register(form: Registration, request: Request, db: Db, limiter: Limiter) -> None:
    """Create an account from an invitation. The address must then be verified."""
    limiter.hit("register", client_address(request), 20, HOUR)
    service.register(db, form)


@router.post("/verify", operation_id="verifyEmail", status_code=204)
def verify(form: LinkToken, request: Request, db: Db, limiter: Limiter) -> None:
    """Confirm an address with the link of the email."""
    limiter.hit("link", client_address(request), 30, HOUR)
    service.verify_email(db, form.token)


@router.post("/verification", operation_id="requestVerification", status_code=202)
def request_verification(form: EmailRequest, request: Request, db: Db, limiter: Limiter) -> None:
    """Send the verification email again. The answer never tells if the address is known."""
    _limit_email(limiter, request, form.email)
    service.request_verification(db, form.email)


@router.post("/login", operation_id="signIn")
def login(
    form: Credentials,
    request: Request,
    response: Response,
    db: Db,
    limiter: Limiter,
    settings: AppSettings,
) -> SessionState:
    """Open a session in this browser."""
    limiter.hit("login-address", client_address(request), 100, QUARTER)
    limiter.hit("login", form.email, 10, QUARTER)
    user = service.check_credentials(db, form.email, form.password)
    service.check_second_factor(db, limiter, user, form.code, settings.app_secret_key)
    hold_back(user, settings)
    token = service.open_session(db, user)
    response.set_cookie(
        SESSION_COOKIE,
        token,
        max_age=int(service.SESSION_LIFETIME.total_seconds()),
        httponly=True,
        samesite="lax",
        secure=settings.uses_https,
    )
    return SessionState(user=describe(user), csrf_token=csrf_token(token))


@router.post("/logout", operation_id="signOut", status_code=204)
def logout(
    _: CurrentUser, response: Response, db: Db, settings: AppSettings, session: SessionToken = None
) -> None:
    """End the session of this browser."""
    service.sign_out(db, session or "")
    forget_session(response, settings)


@router.post("/recover", operation_id="requestRecovery", status_code=202)
def recover(form: EmailRequest, request: Request, db: Db, limiter: Limiter) -> None:
    """Send a link to choose a new password. The answer never tells if the address is known."""
    _limit_email(limiter, request, form.email)
    service.request_recovery(db, form.email)


@router.post("/reset", operation_id="resetPassword", status_code=204)
def reset(form: PasswordReset, request: Request, db: Db, limiter: Limiter) -> None:
    """Choose a new password with the link of the email. Every session ends."""
    limiter.hit("link", client_address(request), 30, HOUR)
    service.reset_password(db, form.token, form.password)
