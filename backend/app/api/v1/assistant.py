"""The assistant: ask for recipes in plain words, or adapt one."""

from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Header, Response
from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from app.ai.orchestration import service
from app.ai.orchestration.models import AiRun, AssistantThread
from app.ai.orchestration.reading import RunAnswer, read_answer
from app.api.v1.dependencies import AppSettings, CurrentUser, Db, Limiter
from app.api.v1.token_access import AssistantUser
from app.core.config import Settings
from app.modules.accounts.models import Role, User
from app.modules.household.models import Appliance

router = APIRouter(prefix="/assistant", tags=["assistant"])

Question = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=2, max_length=1000, pattern=r"^[^\x00]*$"),
]


class RunRequest(BaseModel):
    """A question, or with `recipe` a change to make to that recipe."""

    model_config = ConfigDict(extra="forbid")

    question: Question
    thread_id: UUID | None = None
    recipe: Annotated[str, Field(max_length=200)] | None = None
    servings: Annotated[int, Field(ge=1, le=50)] | None = None
    appliance: Appliance | None = None


class Run(BaseModel):
    """A request and, once it is done, its answer. Ask again until `status` is final."""

    id: UUID
    thread_id: UUID
    kind: Literal["ask", "adapt"]
    question: str
    status: Literal["queued", "running", "succeeded", "failed", "canceled"]
    stage: str | None
    error: str | None
    created_at: datetime
    answer: RunAnswer | None
    saved_recipe_id: UUID | None


class Thread(BaseModel):
    """A conversation."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    updated_at: datetime


class ThreadList(BaseModel):
    """The conversations of the person."""

    items: list[Thread]
    writes: bool = Field(description="False: no model answers, the assistant only searches.")


class ThreadDetail(Thread):
    """A conversation with its requests."""

    runs: list[Run]


class SavedRecipe(BaseModel):
    """The private draft made from an answer."""

    recipe_id: UUID


def _may_write(settings: Settings, user: User) -> bool:
    if not settings.anthropic_api_key.get_secret_value():
        return False
    return settings.ai_open_to == "everyone" or user.role == Role.ADMINISTRATOR


def _describe(db: Db, user: User, run: AiRun) -> Run:
    values = {name: getattr(run, name) for name in Run.model_fields if name != "answer"}
    return Run.model_validate(values | {"answer": read_answer(db, user, run)})


@router.post("/runs", operation_id="startRun", status_code=202)
def start_run(
    body: RunRequest,
    idempotency_key: Annotated[UUID, Header()],
    user: AssistantUser,
    db: Db,
    limiter: Limiter,
    settings: AppSettings,
) -> Run:
    """Ask a question. The answer comes later: read the run until it is over."""
    limiter.hit("assistant", str(user.id), limit=30, seconds=3600)
    options = body.model_dump(mode="json", include={"servings", "appliance"}, exclude_none=True)
    run, _ = service.start_run(
        db,
        user,
        key=idempotency_key,
        question=body.question,
        may_write=_may_write(settings, user),
        thread_id=body.thread_id,
        slug=body.recipe,
        options=options,
    )
    return _describe(db, user, run)


@router.get("/runs/{run_id}", operation_id="getRun")
def get_run(run_id: UUID, user: AssistantUser, db: Db, response: Response) -> Run:
    """Return a request and its answer."""
    response.headers["Cache-Control"] = "no-store"
    return _describe(db, user, service.find_run(db, user, run_id))


@router.post("/runs/{run_id}/cancel", operation_id="cancelRun")
def cancel_run(run_id: UUID, user: CurrentUser, db: Db) -> Run:
    """Stop a request. One that is over stays as it is."""
    run = service.find_run(db, user, run_id, lock=True)
    service.cancel_run(run)
    db.flush()
    db.refresh(run)
    return _describe(db, user, run)


@router.post("/runs/{run_id}/save", operation_id="saveRunRecipe")
def save_recipe(run_id: UUID, user: CurrentUser, db: Db) -> SavedRecipe:
    """Copy the recipe of an answer to the studio, as a private draft."""
    run = service.find_run(db, user, run_id, lock=True)
    return SavedRecipe(recipe_id=service.save_recipe(db, user, run))


@router.get("/threads", operation_id="listThreads")
def list_threads(user: CurrentUser, db: Db, settings: AppSettings) -> ThreadList:
    """List the conversations, the latest first."""
    threads = [Thread.model_validate(thread) for thread in service.list_threads(db, user)]
    return ThreadList(items=threads, writes=_may_write(settings, user))


@router.get("/threads/{thread_id}", operation_id="getThread")
def get_thread(thread_id: UUID, user: CurrentUser, db: Db) -> ThreadDetail:
    """Return a conversation and all its answers."""
    thread: AssistantThread = service.find_thread(db, user, thread_id)
    runs = [_describe(db, user, run) for run in service.list_runs(db, thread)]
    return ThreadDetail(id=thread.id, title=thread.title, updated_at=thread.updated_at, runs=runs)


@router.delete("/threads/{thread_id}", operation_id="deleteThread", status_code=204)
def delete_thread(thread_id: UUID, user: CurrentUser, db: Db) -> None:
    """Delete a conversation for good. The recipes saved from it stay."""
    db.delete(service.find_thread(db, user, thread_id))
