"""Read the pages that wait, one at a time, and put the recipes in the review queue."""

import hashlib
import logging
from datetime import UTC, datetime
from time import monotonic
from typing import Any
from uuid import UUID

from celery.exceptions import SoftTimeLimitExceeded
from sqlalchemy import func, select, text

from app.core.errors import ApiError
from app.infrastructure.orm import SessionFactory
from app.infrastructure.storage import FileStore
from app.modules.catalog.models import Origin
from app.modules.imports.cookbook import read_page
from app.modules.imports.models import ImportItem, ImportStatus
from app.modules.imports.rights import (
    TEXT_LICENSE,
    TEXT_LICENSE_URL,
    check_text_license,
    read_photo_credits,
)
from app.modules.imports.service import RUN
from app.modules.imports.source import RecipeSource, SourcePage, SourceUnavailableError
from app.modules.imports.wikitext import PageRefusedError
from app.modules.media.service import MediaWork, is_ready, receive
from app.modules.outbox.service import Handler, enqueue
from app.modules.studio.content import DraftContent, DraftPhoto, complete
from app.modules.studio.service import create_draft, submit

logger = logging.getLogger(__name__)

# One run must end well before the time limit of the worker. The next one goes on.
LONGEST_RUN_SECONDS = 60.0
# Any number, the same for every worker.
_LOCK = 7_260_814
_CHANGES = (
    "Rearranged for this site: quantities separated from the ingredients, repeated measures "
    "left out. Notes and variations are on the original page."
)


class ImportWork:
    """The part of the import that the worker does. It can stop and start again anywhere."""

    def __init__(
        self, factory: SessionFactory, store: FileStore, source: RecipeSource, media: MediaWork
    ) -> None:
        self._factory = factory
        self._store = store
        self._source = source
        self._media = media

    def handlers(self) -> dict[str, Handler]:
        """Return the work by kind."""
        return {RUN: self._run}

    def _run(self, _payload: dict[str, Any]) -> None:
        with self._factory() as guard:
            # Two workers would send two requests at the same time to the site.
            if not guard.scalar(text("SELECT pg_try_advisory_xact_lock(:key)"), {"key": _LOCK}):
                return
            end = monotonic() + LONGEST_RUN_SECONDS
            while (item := self._next()) is not None:
                self._import(item)
                if monotonic() >= end:
                    break
        # Looked at again without the lock: another worker may have just given up on a new page.
        if self._next():
            with self._factory.begin() as db:
                enqueue(db, RUN, {})

    def _next(self) -> ImportItem | None:
        with self._factory() as db:
            waiting = select(ImportItem).where(ImportItem.status == ImportStatus.WAITING)
            return db.scalar(waiting.order_by(ImportItem.id).limit(1))

    def _import(self, item: ImportItem) -> None:
        try:
            self._stage(item)
        except (SourceUnavailableError, SoftTimeLimitExceeded):
            # The page stays in the queue and the outbox tries again later.
            raise
        except PageRefusedError as refused:
            self._refuse(item.id, str(refused))
        except Exception as error:
            # One strange page must not stop the others.
            logger.exception("Import %s failed (%s)", item.id, type(error).__name__)
            self._refuse(item.id, "broken")

    def _refuse(self, item_id: UUID, reason: str) -> None:
        with self._factory.begin() as db:
            item = db.get_one(ImportItem, item_id)
            item.status, item.reason = ImportStatus.REFUSED, reason
            item.updated_at = func.now()

    def _stage(self, item: ImportItem) -> None:
        page = self._source.find_page(item.page)
        if page is None:
            raise PageRefusedError("not_found")
        check_text_license(page.license_url)
        read = read_page(page.title, page.markup, item.country_code)
        source = _write_credits(page)
        try:
            complete(read.content, source)
        except ApiError as error:
            missing = "description" in (error.fields or [])
            raise PageRefusedError("no_description" if missing else "incomplete") from error
        content_hash = _hash(read.content)
        self._refuse_duplicate(item.id, content_hash)
        content = read.content
        if read.photo_name:
            content = content.model_copy(update={"photo": self._fetch_photo(read.photo_name, page)})
        with self._factory.begin() as db:
            draft = create_draft(db, None, content, origin=Origin.IMPORTED, source=source)
            submit(db, draft)
            current = db.get_one(ImportItem, item.id)
            current.status, current.content_hash = ImportStatus.STAGED, content_hash
            current.recipe_id = draft.recipe_id
            current.updated_at = func.now()

    def _refuse_duplicate(self, item_id: UUID, content_hash: str) -> None:
        with self._factory() as db:
            same = select(ImportItem.id).where(
                ImportItem.content_hash == content_hash, ImportItem.id != item_id
            )
            if db.scalar(same):
                raise PageRefusedError("duplicate")

    def _fetch_photo(self, name: str, page: SourcePage) -> DraftPhoto | None:
        """Return the photo when its license allows it. A recipe without a photo is still good."""
        photo = self._source.find_photo(name)
        credits = read_photo_credits(photo) if photo else None
        if photo is None or credits is None:
            return None
        try:
            with self._factory.begin() as db:
                media_id = receive(db, self._store, self._source.download(photo), None).id
        except ApiError:
            return None
        self._media.prepare(media_id)
        with self._factory() as db:
            if not is_ready(db, media_id):
                return None
        title = page.title.removeprefix("Cookbook:")
        return DraftPhoto(media_id=media_id, alt_text=title, rights="licensed", **credits)


def _write_credits(page: SourcePage) -> dict[str, Any]:
    return {
        "title": page.title.removeprefix("Cookbook:"),
        "url": page.url,
        "attribution": "Wikibooks contributors",
        "license": TEXT_LICENSE,
        "license_url": TEXT_LICENSE_URL,
        "revision": page.revision,
        "retrieved_at": datetime.now(UTC).isoformat(),
        "changes": _CHANGES,
    }


def _hash(content: DraftContent) -> str:
    """Recognize the same recipe under another title."""
    words = [line.name for line in content.ingredients] + [s.instruction for s in content.steps]
    return hashlib.sha256("\n".join(words).casefold().encode()).hexdigest()
