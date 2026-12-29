"""Receive a photo of a pantry, and read its foods in the worker."""

import logging
from datetime import timedelta
from typing import Any
from uuid import UUID

from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from app.ai.orchestration.meter import Meter
from app.ai.orchestration.models import RunStatus
from app.ai.photos.models import PantryPhoto, PhotoKind
from app.ai.photos.receipts import read_receipt
from app.ai.providers.base import ModelError, Task
from app.ai.schemas.outputs import SeenFood, SeenFoods
from app.core.errors import ApiError
from app.infrastructure.orm import SessionFactory
from app.infrastructure.storage import FileStore
from app.modules.catalog.foods import read_foods, words_of
from app.modules.media.images import ImageRefusedError, render_copies
from app.modules.media.service import check_photo
from app.modules.outbox.service import Handler, enqueue

logger = logging.getLogger(__name__)

READ = "pantry.read_photo"
SEE = Task("see", SeenFoods, max_tokens=8_000)
KEPT_FOR = timedelta(days=1)


def _key(photo_id: UUID) -> str:
    return f"pantry/{photo_id}"


def receive(
    db: Session,
    store: FileStore,
    content: bytes,
    user_id: UUID,
    kind: PhotoKind = PhotoKind.SHELF,
) -> PantryPhoto:
    """Keep the photo until the worker has read it."""
    check_photo(content)
    photo = PantryPhoto(user_id=user_id, kind=kind)
    db.add(photo)
    db.flush()
    store.put(_key(photo.id), content, "application/octet-stream")
    enqueue(db, READ, {"photo_id": str(photo.id)})
    return photo


def find_photo(
    db: Session, photo_id: UUID, user_id: UUID, kind: PhotoKind = PhotoKind.SHELF
) -> PantryPhoto:
    """Return a photo of this person. That of someone else does not exist."""
    photo = db.get(PantryPhoto, photo_id)
    if photo is None or photo.user_id != user_id or photo.kind != kind:
        raise ApiError(404, "not_found", "This photo is not here.")
    return photo


def purge_photos(db: Session, store: FileStore) -> None:
    """Forget the photos of yesterday, and any file that a stopped worker left."""
    old = select(PantryPhoto).where(PantryPhoto.created_at < func.now() - KEPT_FOR)
    for photo in db.scalars(old.with_for_update(skip_locked=True)):
        store.delete(_key(photo.id))
        db.delete(photo)


def read_photo(meter: Meter, content: bytes) -> list[dict[str, Any]]:
    """Return the foods of a photo. Only its pixels are sent: no place, no date, no name."""
    copies, _ = render_copies(content)
    seen = meter.ask(SEE, {}, image=copies["large"])
    by_name = {" ".join(words_of(food.name)) or food.name.lower(): food for food in seen.foods}
    return [_describe(food) for food in by_name.values()]


def _describe(food: SeenFood) -> dict[str, Any]:
    quantity = f"{food.quantity:g}" if food.quantity else None
    return {
        "name": food.name.strip(),
        "quantity": quantity,
        "unit": food.unit if quantity else None,
        # A word that the site does not know as a food is never ticked in advance.
        "sure": food.sure and read_foods(food.name).known,
    }


class PhotoWork:
    """Never raises after the photo was sent: a second attempt would be paid a second time."""

    def __init__(self, factory: SessionFactory, store: FileStore, meter: Meter) -> None:
        self._factory = factory
        self._store = store
        self._meter = meter

    def handlers(self) -> dict[str, Handler]:
        """Return the work by kind."""
        return {READ: self._read}

    def _read(self, payload: dict[str, Any]) -> None:
        photo_id = UUID(payload["photo_id"])
        if kind := self._claim(photo_id):
            self._finish(photo_id, **self._try(photo_id, kind))
        self._store.delete(_key(photo_id))

    def _try(self, photo_id: UUID, kind: str) -> dict[str, Any]:
        try:
            content = self._store.get(_key(photo_id))
            if content is None:
                raise FileNotFoundError
            if kind == PhotoKind.RECEIPT:
                values = read_receipt(self._meter, content)
            else:
                values = {"foods": read_photo(self._meter, content)}
        except ModelError as error:
            return {"status": RunStatus.FAILED, "error": error.code}
        except ImageRefusedError as error:
            return {"status": RunStatus.FAILED, "error": str(error)}
        except Exception as error:
            logger.error("A photo could not be read (%s)", type(error).__name__)
            return {"status": RunStatus.FAILED, "error": "interrupted"}
        return {"status": RunStatus.SUCCEEDED} | values

    def _claim(self, photo_id: UUID) -> str | None:
        with self._factory.begin() as db:
            photo = db.get(PantryPhoto, photo_id, with_for_update=True)
            if photo and photo.status == RunStatus.RUNNING:
                # The worker died in the middle. What was asked may already be paid.
                photo.status, photo.error = RunStatus.FAILED, "interrupted"
            if photo is None or photo.status != RunStatus.QUEUED:
                return None
            photo.status = RunStatus.RUNNING
            return photo.kind

    def _finish(self, photo_id: UUID, **values: Any) -> None:  # noqa: ANN401
        with self._factory.begin() as db:
            db.execute(update(PantryPhoto).where(PantryPhoto.id == photo_id).values(**values))
