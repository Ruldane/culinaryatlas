"""Access tokens of the signed-in person."""

from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter
from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from app.api.v1.dependencies import CurrentUser, Db, Limiter
from app.modules.accounts.api_tokens import (
    Scope,
    create_api_token,
    list_api_tokens,
    revoke_api_token,
)

router = APIRouter(prefix="/me/tokens", tags=["account"])


class TokenRequest(BaseModel):
    """What the token is for, what it opens, and for how long."""

    model_config = ConfigDict(extra="forbid")

    name: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True, min_length=1, max_length=60, pattern=r"^[^\x00]*$"
        ),
    ]
    scopes: Annotated[set[Scope], Field(min_length=1)]
    days: Literal[7, 30, 90]


class TokenItem(BaseModel):
    """A token, without its secret."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    scopes: list[Scope]
    created_at: datetime
    expires_at: datetime
    last_used_at: datetime | None = Field(description="Exact to one hour.")


class TokenList(BaseModel):
    """The tokens that still exist."""

    items: list[TokenItem]


class NewToken(BaseModel):
    """The only answer that ever holds the token."""

    token: str
    item: TokenItem


@router.get("", operation_id="listTokens")
def get_tokens(user: CurrentUser, db: Db) -> TokenList:
    """List the tokens. They cannot be shown again."""
    return TokenList(items=[TokenItem.model_validate(item) for item in list_api_tokens(db, user)])


@router.post("", operation_id="createToken", status_code=201)
def create_token(body: TokenRequest, user: CurrentUser, db: Db, limiter: Limiter) -> NewToken:
    """Create a token and show it once."""
    limiter.hit("create_token", str(user.id), limit=20, seconds=3600)
    record, token = create_api_token(db, user, body.name, body.scopes, body.days)
    return NewToken(token=token, item=TokenItem.model_validate(record))


@router.delete("/{token_id}", operation_id="revokeToken", status_code=204)
def revoke_token(token_id: UUID, user: CurrentUser, db: Db) -> None:
    """Revoke a token at once."""
    revoke_api_token(db, user, token_id)
