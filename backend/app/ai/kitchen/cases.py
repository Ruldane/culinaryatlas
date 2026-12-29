"""The rounds of a search for a lost dish. Each round is one request."""

from uuid import UUID

from sqlalchemy.orm import Session

from app.ai.kitchen.memory import ROUNDS
from app.ai.kitchen.models import HelpKind, KitchenRequest
from app.ai.kitchen.service import find_request, start_request
from app.ai.orchestration.models import RunStatus
from app.core.errors import ApiError


def open_case(db: Session, user_id: UUID, memory: str) -> KitchenRequest:
    """Start with what the person remembers."""
    question = {"memory": memory, "clues": [], "round": 1}
    return start_request(db, user_id, HelpKind.MEMORY, question)


def find_case(db: Session, user_id: UUID, round_id: UUID) -> KitchenRequest:
    """Return a round of this person."""
    request = find_request(db, user_id, round_id)
    if request.kind != HelpKind.MEMORY:
        raise ApiError(404, "not_found", "This request is not here.")
    return request


def answer_case(db: Session, user_id: UUID, round_id: UUID, answers: list[str]) -> KitchenRequest:
    """Add the answers to the clues, and look again."""
    last = find_case(db, user_id, round_id)
    questions = last.result.get("questions", [])
    if last.status != RunStatus.SUCCEEDED or not questions or last.question["round"] >= ROUNDS:
        raise ApiError(409, "case_closed", "This round waits for no answer.")
    if len(answers) != len(questions):
        raise ApiError(422, "wrong_answers", "Give one answer for each question.")
    pairs = zip(questions, answers, strict=True)
    clues = last.question["clues"] + [
        {"question": question, "answer": answer} for question, answer in pairs if answer
    ]
    question = {
        "memory": last.question["memory"],
        "clues": clues,
        "round": last.question["round"] + 1,
    }
    return start_request(db, user_id, HelpKind.MEMORY, question)
