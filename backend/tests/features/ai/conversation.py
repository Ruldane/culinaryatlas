"""Talk to the assistant, with a model whose answers the test writes."""

from collections.abc import Iterable
from typing import Any
from uuid import uuid4

from pydantic import BaseModel

from app.ai.providers.base import ModelError, Reply, Task, Usage, Web
from app.ai.providers.fake import FakeModel
from tests.features.browser import Browser
from tests.features.mailbox import Mailbox


class Scripted:
    """Gives the prepared answers in order. An answer can be an error to raise."""

    name = "fake"

    def __init__(self, *answers: dict[str, Any] | ModelError, sources: Iterable[str] = ()) -> None:
        self._answers = list(answers)
        self._sources = frozenset(sources)
        self.asked: list[tuple[str, dict[str, Any]]] = []
        self.images: list[bytes | None] = []
        self.webs: list[Web | None] = []

    def answer[Output: BaseModel](
        self, task: Task[Output], data: dict[str, Any], seconds: float, image: bytes | None = None
    ) -> Reply[Output]:
        """Check the shape as the real provider does."""
        assert 0 < seconds <= (180 if task.web else 120)
        self.asked.append((task.name, data))
        self.images.append(image)
        self.webs.append(task.web)
        answer = self._answers.pop(0)
        if isinstance(answer, ModelError):
            raise answer
        usage = Usage("claude-opus-5-6", 1000, 100)
        return Reply(task.output.model_validate(answer), usage, self._sources)


def understood(**changes: Any) -> dict[str, Any]:  # noqa: ANN401
    return {
        "intent": "find",
        "search": "soup",
        "ingredients": [],
        "leave_out_groups": [],
        "leave_out_foods": [],
        "max_minutes": None,
        "servings": None,
        "question_back": None,
    } | changes


def written(**changes: Any) -> dict[str, Any]:  # noqa: ANN401
    """A valid recipe of the model. Named values replace its own."""
    recipe = FakeModel().answer(
        Task("create", _Any, 1), {"ingredients": ["carrot"], "servings": 2}, 1
    )
    return recipe.output.model_dump() | changes


class _Any(BaseModel):
    model_config = {"extra": "allow"}


def send(cook: Browser, question: str, **body: Any) -> Any:  # noqa: ANN401
    key = body.pop("key", None) or str(uuid4())
    return cook.post(
        "/assistant/runs", {"question": question} | body, headers={"Idempotency-Key": key}
    )


def ask(cook: Browser, mailbox: Mailbox, question: str, **body: Any) -> Any:  # noqa: ANN401
    """Ask, let the worker answer, and return the finished run."""
    response = send(cook, question, **body)
    assert response.status_code == 202, response.text
    mailbox.deliver()
    return cook.get(f"/assistant/runs/{response.json()['id']}").json()
