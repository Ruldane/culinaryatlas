"""Single-use invitations: the only way to register."""

from datetime import datetime, timedelta
from uuid import UUID

from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from app.core.errors import ApiError
from app.modules.accounts.models import Invitation, Profile, Role
from app.modules.accounts.secrets import hash_token, new_token

LIFETIME = timedelta(days=7)


def create_invitation(db: Session, role: Role, created_by: UUID | None) -> str:
    """Store an invitation and return its token, which cannot be read again later."""
    token = new_token()
    db.add(
        Invitation(
            token_hash=hash_token(token),
            role=role,
            created_by=created_by,
            expires_at=func.now() + LIFETIME,
        )
    )
    return token


def claim_invitation(db: Session, token: str) -> Invitation:
    """Use an invitation. Two people with the same link wait here, and only one gets it."""
    invitation: Invitation | None = db.scalar(
        update(Invitation)
        .where(
            Invitation.token_hash == hash_token(token),
            Invitation.used_at.is_(None),
            Invitation.expires_at > func.now(),
        )
        .values(used_at=func.now())
        .returning(Invitation)
    )
    if invitation is None:
        raise ApiError(
            403, "invitation_invalid", "This invitation has expired or has already been used."
        )
    return invitation


def list_invitations(db: Session) -> list[tuple[UUID, datetime, datetime, str | None]]:
    """Return the latest invitations, with the handle of the person who used each."""
    rows = db.execute(
        select(Invitation.id, Invitation.created_at, Invitation.expires_at, Profile.handle)
        .outerjoin(Profile, Profile.user_id == Invitation.used_by)
        .order_by(Invitation.created_at.desc(), Invitation.id)
        .limit(100)
    )
    return [(id_, created, expires, handle) for id_, created, expires, handle in rows]
