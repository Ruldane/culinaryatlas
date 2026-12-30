"""The rights of a person over their own data."""

from typing import Any

from fastapi import APIRouter, Response

from app.api.v1.auth import forget_session
from app.api.v1.dependencies import AppSettings, CurrentUser, Db, Limiter
from app.modules.accounts.schemas import CurrentPassword
from app.modules.accounts.service import confirm_password
from app.sitewide.privacy.erasure import erase_account
from app.sitewide.privacy.export import export_person

router = APIRouter(prefix="/me", tags=["accounts"])


@router.get("/export", operation_id="exportMyData")
def export_my_data(
    user: CurrentUser, db: Db, limiter: Limiter, response: Response
) -> dict[str, list[dict[str, Any]]]:
    """Return everything that the site keeps about the signed-in person."""
    limiter.hit("export", str(user.id), limit=5, seconds=3600)
    response.headers["Cache-Control"] = "no-store"
    response.headers["Content-Disposition"] = 'attachment; filename="culinary-atlas.json"'
    return export_person(db, user.id)


@router.post("/delete", operation_id="deleteMyAccount", status_code=204)
def delete_my_account(
    body: CurrentPassword,
    user: CurrentUser,
    db: Db,
    limiter: Limiter,
    settings: AppSettings,
    response: Response,
) -> None:
    """Delete the account for good, with its recipes, photos, comments and messages."""
    confirm_password(db, limiter, user, body, settings)
    erase_account(db, user)
    forget_session(response, settings)
