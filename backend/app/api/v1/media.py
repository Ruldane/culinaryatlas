"""Photos. The files pass through the API, so the store stays out of reach."""

from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, Header, Request, Response
from pydantic import BaseModel, ConfigDict

from app.api.v1.dependencies import CurrentUser, Db, Limiter, Store, Visitor
from app.core.errors import ApiError
from app.modules.media.service import read_copy, receive
from app.modules.studio.photos import find_asset

MAX_BYTES = 10 * 1024 * 1024
router = APIRouter(prefix="/media", tags=["media"])


class MediaState(BaseModel):
    """A photo and how far its preparation is."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    status: Literal["processing", "ready", "refused"]


async def read_file(user: CurrentUser, request: Request, limiter: Limiter) -> bytes:
    """Read the file of a signed-in person, and stop as soon as it is too long."""
    limiter.hit("upload", str(user.id), limit=40, seconds=3600)
    content = bytearray()
    async for chunk in request.stream():
        content += chunk
        if len(content) > MAX_BYTES:
            raise ApiError(413, "file_too_large", "This file is larger than 10 MB.")
    return bytes(content)


FILE = {
    "required": True,
    "content": {"application/octet-stream": {"schema": {"type": "string", "format": "binary"}}},
}


@router.post("", operation_id="uploadPhoto", status_code=202, openapi_extra={"requestBody": FILE})
def upload_photo(
    user: CurrentUser, content: Annotated[bytes, Depends(read_file)], db: Db, store: Store
) -> MediaState:
    """Receive a photo as the body of the request. Its copies are prepared afterwards."""
    return MediaState.model_validate(receive(db, store, content, user.id))


@router.get("/{media_id}", operation_id="getPhoto")
def get_photo(media_id: UUID, db: Db, visitor: Visitor) -> MediaState:
    """Tell whether a photo is ready."""
    return MediaState.model_validate(find_asset(db, media_id, visitor))


@router.get(
    "/{media_id}/{size}",
    operation_id="getPhotoFile",
    response_class=Response,
    responses={200: {"content": {"image/webp": {}}}},
)
def get_photo_file(
    media_id: UUID,
    size: Literal["small", "medium", "large"],
    db: Db,
    store: Store,
    visitor: Visitor,
    if_none_match: Annotated[str | None, Header(include_in_schema=False)] = None,
) -> Response:
    """Return one copy of a photo."""
    asset = find_asset(db, media_id, visitor)
    # The browser asks again each time, so a withdrawn photo disappears at once.
    headers = {
        "ETag": f'"{asset.folder[:16]}-{size}"',
        "Cache-Control": "private, no-cache",
        "X-Content-Type-Options": "nosniff",
    }
    if if_none_match == headers["ETag"]:
        return Response(status_code=304, headers=headers)
    return Response(read_copy(store, asset, size), media_type="image/webp", headers=headers)
