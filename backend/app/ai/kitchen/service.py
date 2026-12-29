"""Receive the requests of a cook, and answer them in the worker."""

import logging
from collections.abc import Callable
from datetime import timedelta
from typing import Any
from uuid import UUID

from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from app.ai.kitchen.memory import solve
from app.ai.kitchen.models import HelpKind, KitchenRequest
from app.ai.kitchen.shopping import find_prices
from app.ai.kitchen.tasks import listen, read_card, rescue
from app.ai.orchestration.meter import Meter
from app.ai.orchestration.models import RunStatus
from app.ai.providers.base import ModelError
from app.core.errors import ApiError
from app.infrastructure.embeddings import Embedder
from app.infrastructure.orm import SessionFactory
from app.infrastructure.storage import FileStore
from app.modules.catalog.matching import LeftOut
from app.modules.catalog.models import Recipe, RecipeVersion
from app.modules.catalog.reading import is_public
from app.modules.household.preferences import read_preferences
from app.modules.media.images import ImageRefusedError
from app.modules.media.service import check_photo
from app.modules.outbox.service import Handler, enqueue
from app.modules.studio.content import DraftContent, from_version
from app.modules.studio.service import create_draft

logger = logging.getLogger(__name__)

ANSWER = "kitchen.answer"
KEPT_FOR = timedelta(days=7)


def _key(request_id: UUID) -> str:
    return f"cards/{request_id}"


def start_request(
    db: Session, user_id: UUID, kind: HelpKind, question: dict[str, Any]
) -> KitchenRequest:
    """Keep a request until the worker answers it."""
    request = KitchenRequest(user_id=user_id, kind=kind, question=question)
    db.add(request)
    db.flush()
    enqueue(db, ANSWER, {"request_id": str(request.id)})
    return request


def receive_card(db: Session, store: FileStore, content: bytes, user_id: UUID) -> KitchenRequest:
    """Keep the photo of a card until the worker has read it."""
    check_photo(content)
    request = start_request(db, user_id, HelpKind.PHOTO, {})
    store.put(_key(request.id), content, "application/octet-stream")
    return request


def receive_story(db: Session, story: str, user_id: UUID) -> KitchenRequest:
    """Keep a recipe as it was told."""
    return start_request(db, user_id, HelpKind.STORY, {"story": story})


def ask_rescue(db: Session, user_id: UUID, slug: str, step: int, problem: str) -> KitchenRequest:
    """Ask what to do now, at one step of a public recipe."""
    version = db.scalar(
        select(RecipeVersion)
        .join(Recipe, Recipe.published_version_id == RecipeVersion.id)
        .where(Recipe.slug == slug, is_public())
    )
    if version is None or step > len(version.steps):
        raise ApiError(404, "not_found", "This recipe has no such step.")
    recipe = from_version(version).model_copy(update={"photo": None})
    question = {"recipe": recipe.model_dump(mode="json"), "step": step, "problem": problem}
    return start_request(db, user_id, HelpKind.RESCUE, question)


def find_request(
    db: Session, user_id: UUID, request_id: UUID, *, lock: bool = False
) -> KitchenRequest:
    """Return a request of this person. That of someone else does not exist."""
    request = db.get(KitchenRequest, request_id, with_for_update=lock)
    if request is None or request.user_id != user_id:
        raise ApiError(404, "not_found", "This request is not here.")
    return request


def find_help(
    db: Session, user_id: UUID, request_id: UUID, *, lock: bool = False
) -> KitchenRequest:
    """Return a request about a recipe. The others have their own page."""
    request = find_request(db, user_id, request_id, lock=lock)
    if request.kind in (HelpKind.MEMORY, HelpKind.PRICES):
        raise ApiError(404, "not_found", "This request is not here.")
    return request


def save_recipe(db: Session, request: KitchenRequest) -> UUID:
    """Copy the recipe to the studio, once, as a private draft. The words are those of the cook."""
    if request.saved_recipe_id is None:
        if "recipe" not in request.result:
            raise ApiError(409, "nothing_to_save", "There is no recipe to save.")
        content = DraftContent.model_validate(request.result["recipe"])
        request.saved_recipe_id = create_draft(db, request.user_id, content).recipe_id
        db.flush()
    return request.saved_recipe_id


def purge_requests(db: Session, store: FileStore) -> None:
    """Forget the old requests, and any file that a stopped worker left."""
    old = select(KitchenRequest).where(KitchenRequest.created_at < func.now() - KEPT_FOR)
    for request in db.scalars(old.with_for_update(skip_locked=True)):
        if request.kind == HelpKind.PHOTO:
            store.delete(_key(request.id))
        db.delete(request)


class KitchenWork:
    """Never raises after the model was asked: a second attempt would be paid a second time."""

    def __init__(
        self,
        factory: SessionFactory,
        store: FileStore,
        meter: Meter,
        embedder: Embedder | None = None,
    ) -> None:
        self._factory = factory
        self._embedder = embedder
        self._store = store
        self._meter = meter

    def handlers(self) -> dict[str, Handler]:
        """Return the work by kind."""
        return {ANSWER: self._answer}

    def _answer(self, payload: dict[str, Any]) -> None:
        request_id = UUID(payload["request_id"])
        answer = self._claim(request_id)
        if answer:
            values = self._try(answer)
            with self._factory.begin() as db:
                mine = KitchenRequest.id == request_id
                db.execute(update(KitchenRequest).where(mine).values(**values))
        self._store.delete(_key(request_id))

    def _claim(self, request_id: UUID) -> Callable[[], dict[str, Any]] | None:
        """Take the request, and return how to answer it."""
        with self._factory.begin() as db:
            request = db.get(KitchenRequest, request_id, with_for_update=True)
            if request and request.status == RunStatus.RUNNING:
                # The worker died in the middle. What was asked may already be paid.
                request.status, request.error = RunStatus.FAILED, "interrupted"
            if request is None or request.status != RunStatus.QUEUED:
                return None
            request.status = RunStatus.RUNNING
            question = request.question
            if request.kind == HelpKind.STORY:
                return lambda: listen(self._meter, question["story"])
            if request.kind == HelpKind.MEMORY:
                return lambda: solve(self._factory, self._embedder, self._meter, question)
            if request.kind == HelpKind.PRICES:
                return lambda: find_prices(self._factory, self._meter, question)
            if request.kind == HelpKind.RESCUE:
                saved = read_preferences(db, request.user_id)
                left_out = LeftOut(
                    frozenset(saved.excluded_groups), frozenset(saved.excluded_foods)
                )
                return lambda: rescue(self._meter, question, left_out)
            return lambda: self._read_card(request_id)

    def _read_card(self, request_id: UUID) -> dict[str, Any]:
        content = self._store.get(_key(request_id))
        if content is None:
            raise FileNotFoundError
        return read_card(self._meter, content)

    def _try(self, answer: Callable[[], dict[str, Any]]) -> dict[str, Any]:
        try:
            result = answer()
        except ModelError as error:
            return {"status": RunStatus.FAILED, "error": error.code}
        except ImageRefusedError as error:
            return {"status": RunStatus.FAILED, "error": str(error)}
        except Exception as error:
            # Only the type: the text of an error can hold the words of the person.
            logger.error("A kitchen request failed (%s)", type(error).__name__)
            return {"status": RunStatus.FAILED, "error": "interrupted"}
        return {"status": RunStatus.SUCCEEDED, "result": result}
