"""Ask, read, stop and keep: what the endpoints do with the runs."""

from typing import Any
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.ai.orchestration.models import ACTIVE, AiRun, AssistantThread, RunKind, RunStatus
from app.ai.schemas.results import RunResult
from app.core.errors import ApiError
from app.modules.accounts.models import User
from app.modules.catalog.models import Origin, Recipe, RecipeVersion
from app.modules.catalog.reading import is_public
from app.modules.outbox.service import enqueue
from app.modules.studio.service import copy_source, create_draft

RUN = "assistant.run"
MAX_THREADS = 200
TITLE_LENGTH = 80


def start_run(
    db: Session,
    user: User,
    *,
    key: UUID,
    question: str,
    may_write: bool,
    thread_id: UUID | None = None,
    slug: str | None = None,
    options: dict[str, Any] | None = None,
) -> tuple[AiRun, bool]:
    """Accept a request. The same key returns the same run, and False."""
    # Two requests of one person wait for each other here.
    db.execute(select(User.id).where(User.id == user.id).with_for_update())
    known = db.scalar(select(AiRun).where(AiRun.user_id == user.id, AiRun.request_key == key))
    if known:
        return known, False
    if db.scalar(select(AiRun.id).where(AiRun.user_id == user.id, AiRun.status.in_(ACTIVE))):
        raise ApiError(409, "assistant_busy", "Wait for the current answer, or stop it.")
    parent = _find_parent(db, slug) if slug else None
    if parent and not may_write:
        raise ApiError(503, "assistant_off", "The assistant cannot write recipes now.")
    thread = _open_thread(db, user, thread_id, question)
    run = AiRun(
        thread_id=thread.id,
        user_id=user.id,
        request_key=key,
        kind=RunKind.ADAPT if parent else RunKind.ASK,
        question=question,
        options=options or {},
        parent_version_id=parent.id if parent else None,
        may_write=may_write,
        status=RunStatus.QUEUED,
    )
    db.add(run)
    db.flush()
    enqueue(db, RUN, {"run_id": str(run.id)})
    return run, True


def _find_parent(db: Session, slug: str) -> RecipeVersion:
    version = db.scalar(
        select(RecipeVersion)
        .join(Recipe, Recipe.published_version_id == RecipeVersion.id)
        .where(Recipe.slug == slug, is_public())
    )
    if version is None:
        raise ApiError(404, "not_found", "This recipe does not exist.")
    return version


def _open_thread(db: Session, user: User, thread_id: UUID | None, question: str) -> AssistantThread:
    if thread_id:
        thread = find_thread(db, user, thread_id)
        thread.updated_at = func.now()
        return thread
    count = select(func.count()).select_from(AssistantThread)
    if (db.scalar(count.where(AssistantThread.user_id == user.id)) or 0) >= MAX_THREADS:
        raise ApiError(409, "too_many_threads", "Delete a conversation before starting another.")
    title = question if len(question) <= TITLE_LENGTH else f"{question[: TITLE_LENGTH - 3]}..."
    thread = AssistantThread(user_id=user.id, title=title)
    db.add(thread)
    db.flush()
    return thread


def list_threads(db: Session, user: User) -> list[AssistantThread]:
    """Return the conversations, the latest first."""
    query = select(AssistantThread).where(AssistantThread.user_id == user.id)
    return list(db.scalars(query.order_by(AssistantThread.updated_at.desc())))


def find_thread(db: Session, user: User, thread_id: UUID) -> AssistantThread:
    """Return a conversation of this person. That of someone else does not exist."""
    thread = db.get(AssistantThread, thread_id)
    if thread is None or thread.user_id != user.id:
        raise ApiError(404, "not_found", "This conversation does not exist.")
    return thread


def list_runs(db: Session, thread: AssistantThread) -> list[AiRun]:
    """Return the requests of a conversation, in order."""
    query = select(AiRun).where(AiRun.thread_id == thread.id)
    return list(db.scalars(query.order_by(AiRun.id)))


def find_run(db: Session, user: User, run_id: UUID, *, lock: bool = False) -> AiRun:
    """Return a run of this person."""
    query = select(AiRun).where(AiRun.id == run_id, AiRun.user_id == user.id)
    run = db.scalar(query.with_for_update() if lock else query)
    if run is None:
        raise ApiError(404, "not_found", "This request does not exist.")
    return run


def cancel_run(run: AiRun) -> None:
    """Stop a run. One that is over stays as it is."""
    if run.status in ACTIVE:
        run.status, run.stage, run.finished_at = RunStatus.CANCELED, None, func.now()


def save_recipe(db: Session, user: User, run: AiRun) -> UUID:
    """Copy the recipe of a run to the studio, private. A second time returns the same draft."""
    result = RunResult.model_validate(run.result) if run.result else None
    if result is None or result.recipe is None:
        raise ApiError(409, "no_recipe", "This answer holds no recipe.")
    if run.saved_recipe_id:
        return run.saved_recipe_id
    parent = db.get(RecipeVersion, run.parent_version_id) if run.parent_version_id else None
    source = copy_source(parent) if parent else None
    if source:
        # The license of the original asks to say that it was changed.
        source["changes"] = "Adapted with AI for Culinary Atlas."
    draft = create_draft(db, user.id, result.recipe, origin=Origin.AI, source=source, parent=parent)
    run.saved_recipe_id = draft.recipe_id
    db.flush()
    return draft.recipe_id
