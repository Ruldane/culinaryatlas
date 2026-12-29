"""Access tokens: they let another program act for a person, within a scope."""

from datetime import timedelta
from enum import StrEnum
from uuid import UUID

from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from app.core.errors import ApiError
from app.modules.accounts.models import ApiToken, User
from app.modules.accounts.secrets import hash_token, new_token

# Recognizable, so that a scanner can find a token that someone published by mistake.
PREFIX = "culinary_"
MOST_TOKENS = 10


class Scope(StrEnum):
    """What a token opens."""

    RECIPE_READ = "recipe:read"
    ASSISTANT_RUN = "assistant:run"
    # Only what the routes of token_access open: never the messages or the account.
    KITCHEN_READ = "kitchen:read"
    KITCHEN_WRITE = "kitchen:write"
    # Pantry, meals, lists, journal and kept recipes: more private, so asked for apart.
    HOUSEHOLD_READ = "household:read"
    HOUSEHOLD_WRITE = "household:write"


def create_api_token(
    db: Session, user: User, name: str, scopes: set[Scope], days: int
) -> tuple[ApiToken, str]:
    """Return the record, and the token itself, which is never readable again."""
    # Locked, so that two requests together cannot pass the limit.
    db.get_one(User, user.id, with_for_update={"of": User})
    if len(list_api_tokens(db, user)) >= MOST_TOKENS:
        raise ApiError(409, "too_many_tokens", "Revoke a token first.")
    token = PREFIX + new_token()
    record = ApiToken(
        user_id=user.id,
        name=name,
        token_hash=hash_token(token),
        scopes=sorted(scopes),
        expires_at=func.now() + timedelta(days=days),
    )
    db.add(record)
    db.flush()
    db.refresh(record)
    return record, token


def list_api_tokens(db: Session, user: User) -> list[ApiToken]:
    """Return the tokens of a person, the latest first."""
    query = select(ApiToken).where(ApiToken.user_id == user.id).order_by(ApiToken.id.desc())
    return list(db.scalars(query))


def revoke_api_token(db: Session, user: User, token_id: UUID) -> None:
    """Delete a token. The program that holds it is refused at its next call."""
    record = db.get(ApiToken, token_id)
    if record is None or record.user_id != user.id:
        raise ApiError(404, "not_found", "This token does not exist.")
    db.delete(record)


def use_api_token(db: Session, token: str) -> tuple[User, ApiToken] | None:
    """Return the person and the record behind a valid token."""
    found = db.execute(
        select(User, ApiToken)
        .join(ApiToken, ApiToken.user_id == User.id)
        .where(
            ApiToken.token_hash == hash_token(token),
            ApiToken.expires_at > func.now(),
            User.status == "active",
        )
    ).one_or_none()
    if found is None:
        return None
    user, record = found
    # Written once an hour at most: reading should not write each time.
    long_ago = func.now() - timedelta(hours=1)
    db.execute(
        update(ApiToken)
        .where(ApiToken.id == record.id, func.coalesce(ApiToken.last_used_at, long_ago) <= long_ago)
        .values(last_used_at=func.now())
    )
    return user, record
