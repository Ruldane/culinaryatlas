"""The few routes that an access token opens. All the others know sessions only."""

from collections.abc import Callable
from typing import Annotated

from fastapi import Depends, Header, Request

from app.api.v1.dependencies import (
    AppSettings,
    Db,
    Limiter,
    SessionToken,
    Visitor,
    hold_back,
    require_user,
)
from app.core.errors import ApiError
from app.modules.accounts.api_tokens import Scope, use_api_token
from app.modules.accounts.models import User

Authorization = Annotated[str | None, Header(include_in_schema=False)]


def _read_token(
    db: Db, limiter: Limiter, settings: AppSettings, authorization: str, scope: Scope
) -> User:
    kind, _, token = authorization.partition(" ")
    found = use_api_token(db, token) if kind.lower() == "bearer" else None
    if found is None:
        raise ApiError(
            401,
            "token_invalid",
            "This access token is wrong, expired or revoked.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user, record = found
    hold_back(user, settings)
    limiter.hit("api_token", str(record.id), limit=60, seconds=60)
    if scope not in record.scopes:
        raise ApiError(403, "scope_missing", f"This access token has no scope {scope}.")
    return user


def read_recipes(
    db: Db,
    limiter: Limiter,
    settings: AppSettings,
    visitor: Visitor,
    authorization: Authorization = None,
) -> User | None:
    """Return the person behind the token or the session, if there is one."""
    if authorization is None:
        return visitor
    return _read_token(db, limiter, settings, authorization, Scope.RECIPE_READ)


def _act(scope: Scope) -> Callable[..., User]:
    """Accept a session, or a token that has this scope."""

    def find_person(
        request: Request,
        db: Db,
        limiter: Limiter,
        settings: AppSettings,
        visitor: Visitor,
        session: SessionToken = None,
        x_csrf_token: Annotated[str, Header(include_in_schema=False)] = "",
        authorization: Authorization = None,
    ) -> User:
        # A browser never adds a token by itself, so only the session needs the CSRF proof.
        if authorization is None:
            return require_user(request, visitor, session, x_csrf_token)
        return _read_token(db, limiter, settings, authorization, scope)

    return find_person


RecipeReader = Annotated[User | None, Depends(read_recipes)]
AssistantUser = Annotated[User, Depends(_act(Scope.ASSISTANT_RUN))]
KitchenReader = Annotated[User, Depends(_act(Scope.KITCHEN_READ))]
KitchenWriter = Annotated[User, Depends(_act(Scope.KITCHEN_WRITE))]
HouseholdReader = Annotated[User, Depends(_act(Scope.HOUSEHOLD_READ))]
HouseholdWriter = Annotated[User, Depends(_act(Scope.HOUSEHOLD_WRITE))]
