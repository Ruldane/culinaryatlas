"""Links sent by email: one purpose, one use, a short life."""

from datetime import timedelta
from uuid import UUID

from sqlalchemy import delete, func
from sqlalchemy.orm import Session

from app.core.errors import ApiError
from app.modules.accounts.models import EmailToken, TokenPurpose, User
from app.modules.accounts.secrets import hash_token, new_token

LIFETIMES = {
    TokenPurpose.VERIFY: timedelta(days=2),
    TokenPurpose.RECOVER: timedelta(hours=1),
}


def replace_email_token(db: Session, user_id: UUID, purpose: TokenPurpose) -> str:
    """Create a link token. The previous one for the same purpose stops working."""
    db.execute(
        delete(EmailToken).where(EmailToken.user_id == user_id, EmailToken.purpose == purpose)
    )
    token = new_token()
    db.add(
        EmailToken(
            token_hash=hash_token(token),
            user_id=user_id,
            purpose=purpose,
            expires_at=func.now() + LIFETIMES[purpose],
        )
    )
    return token


def use_email_token(db: Session, token: str, purpose: TokenPurpose) -> User:
    """Consume a link and return its owner."""
    user_id = db.scalar(
        delete(EmailToken)
        .where(
            EmailToken.token_hash == hash_token(token),
            EmailToken.purpose == purpose,
            EmailToken.expires_at > func.now(),
        )
        .returning(EmailToken.user_id)
    )
    if user_id is None:
        raise ApiError(400, "link_invalid", "This link has expired or has already been used.")
    return db.get_one(User, user_id)
