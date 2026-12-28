"""One error shape for the whole API: a stable code, a safe message and the request ID."""

import logging
from http import HTTPStatus

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from starlette.exceptions import HTTPException
from starlette.middleware.base import RequestResponseEndpoint
from starlette.responses import Response

from app.core.request_id import request_id_var

logger = logging.getLogger(__name__)


class ErrorDetail(BaseModel):
    """What a client may rely on. The message is for people, the code is for programs."""

    code: str
    message: str
    request_id: str | None
    fields: list[str] | None = None


class ErrorResponse(BaseModel):
    """Envelope of every error."""

    error: ErrorDetail


class ApiError(Exception):
    """A refusal that the client can explain to the person."""

    def __init__(
        self,
        status: int,
        code: str,
        message: str,
        headers: dict[str, str] | None = None,
        fields: list[str] | None = None,
    ) -> None:
        super().__init__(code)
        self.status = status
        self.code = code
        self.message = message
        self.headers = headers or {}
        self.fields = fields


def _respond(status: int, code: str, message: str, fields: list[str] | None = None) -> JSONResponse:
    detail = ErrorDetail(code=code, message=message, request_id=request_id_var.get(), fields=fields)
    body = ErrorResponse(error=detail).model_dump(exclude_none=True)
    return JSONResponse(body, status_code=status)


async def _handle_api_error(_: Request, error: Exception) -> Response:
    assert isinstance(error, ApiError)  # noqa: S101 - registered for this type only
    response = _respond(error.status, error.code, error.message, error.fields)
    response.headers.update(error.headers)
    return response


async def _handle_http_error(_: Request, error: Exception) -> Response:
    assert isinstance(error, HTTPException)  # noqa: S101 - registered for this type only
    status = HTTPStatus(error.status_code)
    response = _respond(status, status.name.lower(), status.phrase)
    response.headers.update(error.headers or {})
    return response


async def _handle_invalid_request(_: Request, error: Exception) -> Response:
    assert isinstance(error, RequestValidationError)  # noqa: S101 - registered for this type only
    # Only field names are returned. The rejected values may be private.
    fields = [".".join(str(part) for part in item["loc"]) for item in error.errors()]
    return _respond(422, "invalid_request", "Some fields are missing or invalid.", fields)


async def _hide_unexpected_errors(request: Request, call_next: RequestResponseEndpoint) -> Response:
    # A middleware rather than an exception handler: Starlette runs the catch-all handler
    # outside every middleware, where the request ID is already gone.
    try:
        return await call_next(request)
    except Exception:
        logger.exception("Unhandled error")
        return _respond(500, "internal_error", "Something went wrong on our side.")


def install_error_handlers(app: FastAPI) -> None:
    """Register the handlers on the application."""
    app.add_exception_handler(ApiError, _handle_api_error)
    app.add_exception_handler(HTTPException, _handle_http_error)
    app.add_exception_handler(RequestValidationError, _handle_invalid_request)
    app.middleware("http")(_hide_unexpected_errors)
