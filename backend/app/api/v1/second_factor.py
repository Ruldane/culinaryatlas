"""The second factor of the signed-in person."""

from fastapi import APIRouter
from pydantic import BaseModel, ConfigDict, Field

from app.api.v1.dependencies import AppSettings, CurrentUser, Db, Limiter, SessionToken
from app.modules.accounts import second_factor
from app.modules.accounts.one_time_codes import readable, setup_address
from app.modules.accounts.schemas import Code, CurrentPassword
from app.modules.accounts.service import confirm_password

router = APIRouter(prefix="/me/second-factor", tags=["accounts"])


class SecondFactorSetup(BaseModel):
    """What an authenticator application needs. Shown once."""

    secret: str
    address: str = Field(description="The content of the QR code.")


class ConfirmCode(BaseModel):
    """The first code of the application."""

    model_config = ConfigDict(extra="forbid")

    code: Code


class RecoveryCodes(BaseModel):
    """Each one replaces a code of the phone, once."""

    codes: list[str]


@router.post("", operation_id="startSecondFactor")
def start(
    body: CurrentPassword, user: CurrentUser, db: Db, limiter: Limiter, settings: AppSettings
) -> SecondFactorSetup:
    """Prepare a secret for an authenticator application. Nothing changes until the first code."""
    confirm_password(db, limiter, user, body, settings)
    secret = second_factor.start(db, user, settings.app_secret_key)
    return SecondFactorSetup(secret=readable(secret), address=setup_address(secret, user.email))


@router.post("/confirm", operation_id="confirmSecondFactor")
def confirm(
    body: ConfirmCode,
    user: CurrentUser,
    db: Db,
    limiter: Limiter,
    settings: AppSettings,
    session: SessionToken = None,
) -> RecoveryCodes:
    """Turn the second factor on. The other sessions of this person end."""
    limiter.hit("second-factor", str(user.id), limit=20, seconds=3600)
    key = settings.app_secret_key
    return RecoveryCodes(codes=second_factor.confirm(db, user, body.code, key, session or ""))


@router.post("/remove", operation_id="removeSecondFactor", status_code=204)
def remove(
    body: CurrentPassword, user: CurrentUser, db: Db, limiter: Limiter, settings: AppSettings
) -> None:
    """Turn it off, with the password and a code."""
    confirm_password(db, limiter, user, body, settings)
    second_factor.remove(db, user)
