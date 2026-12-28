"""Administration."""

from fastapi import APIRouter, Depends

from app.api.v1.dependencies import Administrator, AppSettings, Db, require_administrator
from app.modules.accounts.invitations import create_invitation, list_invitations
from app.modules.accounts.models import Role
from app.modules.accounts.schemas import InvitationList, InvitationSummary, NewInvitation

# The dependency stands on the router, so a new route cannot forget it.
router = APIRouter(prefix="/admin", tags=["admin"], dependencies=[Depends(require_administrator)])


@router.post("/invitations", operation_id="createInvitation", status_code=201)
def invite(admin: Administrator, db: Db, settings: AppSettings) -> NewInvitation:
    """Create a link that lets one person register as a member."""
    token = create_invitation(db, role=Role.MEMBER, created_by=admin.id)
    return NewInvitation(link=f"{settings.app_base_url}/register#invitation={token}")


@router.get("/invitations", operation_id="listInvitations")
def get_invitations(db: Db) -> InvitationList:
    """List the latest invitations. Their links cannot be shown again."""
    return InvitationList(
        items=[
            InvitationSummary(id=id_, created_at=created, expires_at=expires, used_by=handle)
            for id_, created, expires, handle in list_invitations(db)
        ]
    )
