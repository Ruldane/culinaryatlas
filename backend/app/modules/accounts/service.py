"""Registration, sessions and recovery."""

from datetime import timedelta

from pydantic import SecretStr
from sqlalchemy import delete, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.errors import ApiError
from app.infrastructure.rate_limit import RateLimiter
from app.modules.accounts import second_factor
from app.modules.accounts.email_tokens import use_email_token
from app.modules.accounts.emails import RECOVER, VERIFY
from app.modules.accounts.invitations import claim_invitation
from app.modules.accounts.models import (
    ApiToken,
    EmailToken,
    Profile,
    TokenPurpose,
    User,
    UserSession,
)
from app.modules.accounts.schemas import CurrentPassword, ProfileUpdate, Registration
from app.modules.accounts.secrets import (
    hash_password,
    hash_token,
    new_token,
    password_matches,
)
from app.modules.outbox.service import enqueue

SESSION_LIFETIME = timedelta(days=30)

_DUPLICATES = {
    "uq_users_email": ("email_taken", "An account already uses this address."),
    "uq_profiles_handle": ("handle_taken", "Someone already uses this name."),
}


def register(db: Session, form: Registration) -> None:
    """Create an account from an invitation, and ask for the verification email."""
    invitation = claim_invitation(db, form.invitation)
    user = User(
        email=form.email,
        password_hash=hash_password(form.password),
        role=invitation.role,
        profile=Profile(handle=form.handle, display_name=form.display_name),
    )
    db.add(user)
    try:
        db.flush()
    except IntegrityError as error:
        constraint = getattr(getattr(error.orig, "diag", None), "constraint_name", None)
        if constraint not in _DUPLICATES:
            raise
        code, message = _DUPLICATES[constraint]
        raise ApiError(409, code, message) from None
    invitation.used_by = user.id
    request_verification(db, form.email)


def request_verification(db: Session, email: str) -> None:
    """Ask for a verification email, whether or not the address is known."""
    enqueue(db, VERIFY, {"email": email})


def verify_email(db: Session, token: str) -> None:
    """Confirm the address behind a link."""
    user = use_email_token(db, token, TokenPurpose.VERIFY)
    user.email_verified_at = func.now()


def check_credentials(db: Session, email: str, password: str) -> User:
    """Return the person who knows this password."""
    user = db.scalar(select(User).where(User.email == email, User.status == "active"))
    if not password_matches(password, user.password_hash if user else None) or user is None:
        raise ApiError(401, "credentials_invalid", "The address or the password is wrong.")
    if user.email_verified_at is None:
        # Only said to someone who knows the password.
        raise ApiError(403, "email_not_verified", "Confirm your address first.")
    return user


def check_second_factor(
    db: Session, limiter: RateLimiter, user: User, code: str, key: SecretStr
) -> None:
    """Ask for the code of the phone when the person turned that on."""
    if not user.has_second_factor:
        return
    if not code:
        raise ApiError(401, "code_required", "Enter the code of your authenticator application.")
    # Only reached with the right password, so nobody else can use up these attempts.
    limiter.hit("second-factor", str(user.id), limit=20, seconds=3600)
    second_factor.check(db, user, code, key)


def confirm_password(
    db: Session, limiter: RateLimiter, user: User, proof: CurrentPassword, settings: Settings
) -> None:
    """Ask again who is there before a change that matters."""
    limiter.hit("password", str(user.id), limit=10, seconds=900)
    if not password_matches(proof.password, user.password_hash):
        raise ApiError(403, "password_wrong", "This password is wrong.", fields=["password"])
    check_second_factor(db, limiter, user, proof.code, settings.app_secret_key)


def open_session(db: Session, user: User) -> str:
    """Open a session and return its token."""
    token = new_token()
    db.add(
        UserSession(
            token_hash=hash_token(token),
            user_id=user.id,
            expires_at=func.now() + SESSION_LIFETIME,
        )
    )
    return token


def find_session_user(db: Session, token: str) -> User | None:
    """Return the person behind a session cookie, if it is still valid."""
    return db.scalar(
        select(User)
        .join(UserSession, UserSession.user_id == User.id)
        .where(
            UserSession.token_hash == hash_token(token),
            UserSession.expires_at > func.now(),
            User.status == "active",
        )
    )


def sign_out(db: Session, token: str) -> None:
    """End one session."""
    db.execute(delete(UserSession).where(UserSession.token_hash == hash_token(token)))


def request_recovery(db: Session, email: str) -> None:
    """Ask for a recovery email, whether or not the address is known."""
    enqueue(db, RECOVER, {"email": email})


def reset_password(db: Session, token: str, password: str) -> None:
    """Set a new password and close every access: the old one may have been stolen."""
    user = use_email_token(db, token, TokenPurpose.RECOVER)
    user.password_hash = hash_password(password)
    # The person has just proved that the address is theirs.
    user.email_verified_at = user.email_verified_at or func.now()
    db.execute(delete(UserSession).where(UserSession.user_id == user.id))
    db.execute(delete(ApiToken).where(ApiToken.user_id == user.id))


def update_profile(user: User, change: ProfileUpdate) -> None:
    """Change only the fields that were sent."""
    for name, value in change.model_dump(exclude_unset=True).items():
        setattr(user.profile, name, value)


def find_profile(db: Session, handle: str) -> Profile:
    """Return a public profile."""
    profile = db.scalar(
        select(Profile)
        .join(User, User.id == Profile.user_id)
        .where(
            Profile.handle == handle.lower(),
            User.status == "active",
            User.email_verified_at.is_not(None),
        )
    )
    if profile is None:
        raise ApiError(404, "not_found", "Nobody has this name.")
    return profile


def purge_expired(db: Session) -> None:
    """Forget the sessions and the links that no longer work."""
    db.execute(delete(UserSession).where(UserSession.expires_at <= func.now()))
    db.execute(delete(EmailToken).where(EmailToken.expires_at <= func.now()))
    db.execute(delete(ApiToken).where(ApiToken.expires_at <= func.now()))
