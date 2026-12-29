"""The dish of a memory: tell it, answer the questions, read the leads."""

from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, Response
from pydantic import AfterValidator, BaseModel, ConfigDict, Field, StringConstraints

from app.ai.kitchen import cases
from app.ai.kitchen.models import KitchenRequest
from app.api.v1.dependencies import AppSettings, Db, Limiter
from app.api.v1.model_access import may_use_model
from app.api.v1.token_access import AssistantUser
from app.core.errors import ApiError
from app.modules.catalog.schemas import RecipeSummary

router = APIRouter(prefix="/assistant/memories", tags=["assistant"])


def _words(minimum: int, maximum: int) -> StringConstraints:
    return StringConstraints(
        strip_whitespace=True, min_length=minimum, max_length=maximum, pattern=r"^[^\x00]*$"
    )


def _refuse_silence(answers: list[str]) -> list[str]:
    if not any(answers):
        raise ValueError("answer at least one question")
    return answers


class Memory(BaseModel):
    """What the person remembers."""

    model_config = ConfigDict(extra="forbid")

    memory: Annotated[str, _words(20, 3000)]


class Answers(BaseModel):
    """One answer for each question, in the same order. Empty when nothing comes back."""

    model_config = ConfigDict(extra="forbid")

    answers: Annotated[
        list[Annotated[str, _words(0, 500)]],
        Field(min_length=1, max_length=3),
        AfterValidator(_refuse_silence),
    ]


class Clue(BaseModel):
    """A question that was answered."""

    question: str
    answer: str


class Guess(BaseModel):
    """A dish that it may be. An AI proposes it: nothing proves it."""

    name: str
    country: str | None
    why: str
    confidence: Literal["strong", "possible", "faint"]
    recipe: RecipeSummary | None


class MemoryAnswer(BaseModel):
    """What the detective says after this round."""

    message: str
    questions: list[str]
    guesses: list[Guess]


class MemoryRound(BaseModel):
    """One round of the search. Ask again until `status` is final."""

    id: UUID
    status: Literal["queued", "running", "succeeded", "failed"]
    error: str | None
    round: int
    memory: str
    clues: list[Clue]
    answer: MemoryAnswer | None


def _describe(request: KitchenRequest) -> MemoryRound:
    return MemoryRound.model_validate(
        {
            "id": request.id,
            "status": request.status,
            "error": request.error,
            "answer": request.result if request.status == "succeeded" else None,
        }
        | request.question
    )


def _check_access(user: AssistantUser, settings: AppSettings, limiter: Limiter) -> None:
    if not may_use_model(settings, user):
        raise ApiError(409, "model_off", "No model answers for this account.")
    limiter.hit("assistant", str(user.id), limit=30, seconds=3600)


MODEL = [Depends(_check_access)]


@router.post("", operation_id="tellMemory", status_code=202, dependencies=MODEL)
def tell_memory(body: Memory, user: AssistantUser, db: Db) -> MemoryRound:
    """Receive a memory. It is forgotten after a week."""
    return _describe(cases.open_case(db, user.id, body.memory))


@router.post(
    "/{round_id}/answers", operation_id="answerMemory", status_code=202, dependencies=MODEL
)
def answer_memory(round_id: UUID, body: Answers, user: AssistantUser, db: Db) -> MemoryRound:
    """Receive the answers. They start the next round."""
    return _describe(cases.answer_case(db, user.id, round_id, body.answers))


@router.get("/{round_id}", operation_id="getMemory")
def get_memory(round_id: UUID, user: AssistantUser, db: Db, response: Response) -> MemoryRound:
    """Return a round and its answer."""
    response.headers["Cache-Control"] = "no-store"
    return _describe(cases.find_case(db, user.id, round_id))
