"""How a run lives: counted, never done twice, canceled or interrupted."""

from collections.abc import Callable
from typing import Any
from uuid import uuid4

from sqlalchemy import text

from app.ai.providers.base import ModelError
from tests.features.ai.conversation import Scripted, ask, send, understood
from tests.features.browser import error_code
from tests.features.catalog.recipes import AddRecipe
from tests.features.mailbox import Mailbox
from tests.features.people import Join


def test_every_call_is_counted_without_its_words(
    join: Join, mailbox: Mailbox, add_recipe: AddRecipe, scalar: Callable[..., Any]
) -> None:
    add_recipe(title="Lentil soup")
    ada = join()
    mailbox.model = Scripted(understood(), ModelError("model_invalid"))

    run = ask(ada, mailbox, "a secret soup")
    ada.delete(f"/assistant/threads/{run['thread_id']}")

    assert scalar("SELECT string_agg(outcome, ',' ORDER BY id) FROM ai_calls") == (
        "answered,model_invalid"
    )
    # 1000 tokens in at 4 dollars a million, and 100 out at 20 dollars.
    assert scalar("SELECT max(cost_micros) FROM ai_calls") == 6000
    assert scalar("SELECT count(*) FROM ai_calls c WHERE c::text LIKE '%secret%'") == 0
    assert scalar("SELECT count(*) FROM ai_runs") == 0


def test_the_same_request_sent_twice_is_done_once(join: Join, mailbox: Mailbox) -> None:
    ada, key = join(), str(uuid4())

    first, second = send(ada, "soup", key=key), send(ada, "soup", key=key)

    assert first.json()["id"] == second.json()["id"]
    assert len(ada.get("/assistant/threads").json()["items"]) == 1
    assert error_code(send(ada, "another one")) == "assistant_busy"


def test_an_interrupted_run_is_never_paid_twice(
    join: Join,
    mailbox: Mailbox,
    db: Any,  # noqa: ANN401
) -> None:
    ada = join()
    run = send(ada, "soup").json()
    db.execute(text("UPDATE ai_runs SET status = 'running'"))
    db.commit()
    model = mailbox.model = Scripted()

    mailbox.deliver()

    run = ada.get(f"/assistant/runs/{run['id']}").json()
    assert (run["status"], run["error"], model.asked) == ("failed", "interrupted", [])


def test_an_unexpected_error_ends_the_run(join: Join, mailbox: Mailbox) -> None:
    mailbox.model = Scripted()  # No answer is left: IndexError.

    run = ask(join(), mailbox, "soup")

    assert (run["status"], run["error"], run["answer"]) == ("failed", "interrupted", None)


def test_a_canceled_run_gives_nothing(join: Join, mailbox: Mailbox) -> None:
    ada = join()
    run = send(ada, "soup").json()

    assert ada.post(f"/assistant/runs/{run['id']}/cancel").json()["status"] == "canceled"
    model = mailbox.model = Scripted()
    mailbox.deliver()

    assert ada.get(f"/assistant/runs/{run['id']}").json()["status"] == "canceled"
    assert model.asked == []
