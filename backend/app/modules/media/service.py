"""Receive photos, prepare the copies in the background, and serve them."""

import secrets
from datetime import timedelta
from typing import Any
from uuid import UUID

from sqlalchemy import exists, func, select
from sqlalchemy.orm import Session

from app.core.errors import ApiError
from app.infrastructure.orm import SessionFactory
from app.infrastructure.storage import FileStore
from app.modules.accounts.models import Role, User
from app.modules.catalog.models import Recipe, RecipePhoto
from app.modules.catalog.reading import is_public
from app.modules.media.images import SIZES, ImageRefusedError, check_image, render_copies
from app.modules.media.models import MediaAsset, MediaStatus
from app.modules.outbox.service import Handler, enqueue
from app.modules.studio.models import RecipeDraft

PROCESS = "media.process"
DELETE = "media.delete"
# A photo that no recipe uses is forgotten after this delay.
UNUSED_AFTER = timedelta(days=7)

_REFUSALS = {
    "image_type": "This file is not a JPEG, PNG or WebP image.",
    "image_too_large": "This image has too many pixels.",
    "image_too_small": "This image is too small.",
}


def _original(folder: str) -> str:
    return f"incoming/{folder}"


def _copy(folder: str, size: str) -> str:
    return f"photos/{folder}/{size}.webp"


def check_photo(content: bytes) -> None:
    """Refuse a file that is not a photo, before it is kept."""
    try:
        check_image(content)
    except ImageRefusedError as refused:
        raise ApiError(422, str(refused), _REFUSALS[str(refused)]) from refused


def receive(db: Session, store: FileStore, content: bytes, owner_id: UUID | None) -> MediaAsset:
    """Keep a file that looks like a photo, and ask the worker to prepare it."""
    check_photo(content)
    asset = MediaAsset(
        owner_id=owner_id, folder=secrets.token_hex(16), status=MediaStatus.PROCESSING
    )
    db.add(asset)
    db.flush()
    store.put(_original(asset.folder), content, "application/octet-stream")
    enqueue(db, PROCESS, {"media_id": str(asset.id)})
    return asset


def find_asset(db: Session, media_id: UUID, visitor: User | None) -> MediaAsset:
    """Return a photo that this person may see. Any other one looks as if it did not exist."""
    asset = db.get(MediaAsset, media_id)
    if asset and (_is_own(asset, visitor) or _is_published(db, media_id)):
        return asset
    raise ApiError(404, "not_found", "This photo does not exist.")


def _is_own(asset: MediaAsset, visitor: User | None) -> bool:
    return visitor is not None and (
        asset.owner_id == visitor.id or visitor.role == Role.ADMINISTRATOR
    )


def _is_published(db: Session, media_id: UUID) -> bool:
    shown = (
        select(RecipePhoto.version_id)
        .join(Recipe, Recipe.published_version_id == RecipePhoto.version_id)
        .where(RecipePhoto.media_id == media_id, is_public())
    )
    return bool(db.scalar(select(shown.exists())))


def is_ready(db: Session, media_id: UUID) -> bool:
    """Tell whether the copies can be shown."""
    return db.get_one(MediaAsset, media_id).status == MediaStatus.READY


def read_copy(store: FileStore, asset: MediaAsset, size: str) -> bytes:
    """Return one of the prepared copies."""
    content = store.get(_copy(asset.folder, size)) if asset.status == MediaStatus.READY else None
    if content is None:
        raise ApiError(404, "not_found", "This photo is not ready.")
    return content


def remove_assets(db: Session, assets: list[MediaAsset]) -> None:
    """Forget photos. Their files go once this change is committed."""
    for asset in assets:
        enqueue(db, DELETE, {"folder": asset.folder})
        db.delete(asset)


def purge_unused(db: Session) -> None:
    """Forget the photos that were uploaded and never used."""
    unused = select(MediaAsset).where(
        MediaAsset.created_at < func.now() - UNUSED_AFTER,
        ~exists().where(RecipePhoto.media_id == MediaAsset.id),
        ~exists().where(RecipeDraft.media_id == MediaAsset.id),
    )
    remove_assets(db, list(db.scalars(unused.with_for_update(skip_locked=True))))


class MediaWork:
    """The part of the work that the worker does. Every step can run twice."""

    def __init__(self, factory: SessionFactory, store: FileStore) -> None:
        self._factory = factory
        self._store = store

    def handlers(self) -> dict[str, Handler]:
        """Return the work by kind."""
        return {PROCESS: self._process, DELETE: self._delete}

    def _process(self, payload: dict[str, Any]) -> None:
        self.prepare(UUID(payload["media_id"]))

    def prepare(self, media_id: UUID) -> None:
        """Make the copies of a photo. Nothing happens when they are already there."""
        with self._factory() as db:
            asset = db.get(MediaAsset, media_id)
        if asset is None or asset.status != MediaStatus.PROCESSING:
            return
        content = self._store.get(_original(asset.folder))
        if content is None:
            raise FileNotFoundError("the original photo is missing")
        try:
            copies, (width, height) = render_copies(content)
        except ImageRefusedError:
            change: dict[str, Any] = {"status": MediaStatus.REFUSED}
        else:
            for size, copy in copies.items():
                self._store.put(_copy(asset.folder, size), copy, "image/webp")
            change = {"status": MediaStatus.READY, "width": width, "height": height}
        with self._factory.begin() as db:
            current = db.get(MediaAsset, media_id)
            if current:
                for name, value in change.items():
                    setattr(current, name, value)
        self._store.delete(_original(asset.folder))

    def _delete(self, payload: dict[str, Any]) -> None:
        folder = str(payload["folder"])
        self._store.delete(_original(folder), *(_copy(folder, size) for size in SIZES))
