"""Own account and public profiles."""

from fastapi import APIRouter

from app.api.v1.auth import describe
from app.api.v1.dependencies import CurrentUser, Db
from app.modules.accounts import service
from app.modules.accounts.schemas import Me, ProfileUpdate, PublicProfile

router = APIRouter(tags=["accounts"])


@router.get("/me", operation_id="getMe")
def get_me(user: CurrentUser) -> Me:
    """Return the own account."""
    return describe(user)


@router.patch("/me", operation_id="updateMe")
def update_me(change: ProfileUpdate, user: CurrentUser) -> Me:
    """Change the own public profile."""
    service.update_profile(user, change)
    return describe(user)


@router.get("/profiles/{handle}", operation_id="getProfile")
def get_profile(handle: str, db: Db) -> PublicProfile:
    """Return what everyone can see of a person."""
    return PublicProfile.model_validate(service.find_profile(db, handle))
