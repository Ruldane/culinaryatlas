"""The site says when it needs a person."""

from collections.abc import Callable, Iterator
from typing import Any

import pytest
from fastapi import FastAPI
from sqlalchemy import text
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings
from app.manage import read_arguments
from app.modules.accounts.models import Role
from tests.features.browser import Browser, error_code
from tests.features.community.conftest import Published, chief, published
from tests.features.mailbox import Mailbox
from tests.features.people import PASSWORD, Join
from tests.features.studio.conftest import write

__all__ = ["chief", "published", "write"]

Factory = sessionmaker[Session]


@pytest.fixture(autouse=True)
def _searches_by_meaning(running_app: FastAPI) -> Iterator[None]:
    settings: Settings = running_app.state.settings
    running_app.state.settings = settings.model_copy(update={"embeddings_url": "fake"})
    yield
    running_app.state.settings = settings


def change(factory: Factory, statement: str) -> None:
    with factory.begin() as db:
        db.execute(text(statement))


def read(admin: Browser) -> Any:  # noqa: ANN401
    answer = admin.get("/admin/status")
    assert answer.status_code == 200, answer.text
    return answer.json()


def test_a_quiet_site_has_no_problem(join: Join, published: Published, chief: Browser) -> None:
    published(join("ada"))

    status = read(chief)

    assert status["problems"] == []
    assert (status["people"], status["recipes"], status["reviews_waiting"]) == (2, 1, 0)
    assert status["recipes_without_vectors"] == 1


def test_late_and_failed_work_is_a_problem(chief: Browser, factory: Factory) -> None:
    change(factory, "DELETE FROM outbox")
    change(
        factory,
        """INSERT INTO outbox (kind, payload, available_at, failed_at, last_error) VALUES
        ('late', '{}', now() - interval '11 minutes', NULL, NULL),
        ('soon', '{}', now() - interval '9 minutes', NULL, NULL),
        ('dead', '{"email": "ada@example.com"}', now(), now(), 'SMTPException')""",
    )

    status = read(chief)

    assert status["problems"] == ["work_late", "work_failed"]
    assert (status["work_waiting"], status["work_failed"]) == (2, 1)
    assert status["failures"][0]["kind"] == "dead"
    assert "ada@example.com" not in str(status)


def test_the_model_is_watched(chief: Browser, factory: Factory, feature_settings: Settings) -> None:
    budget = int(feature_settings.ai_daily_budget * 1_000_000)
    change(
        factory,
        f"""INSERT INTO ai_calls (task, model, prompt_version, outcome, input_tokens,
            output_tokens, cost_micros, latency_ms, created_at)
        SELECT 'x', 'x', '1', outcome, 1, 1, {budget} / 6, 1, now() - age
        FROM (VALUES ('answered', interval '2 days'), ('answered', interval '1 hour')) AS a
            (outcome, age)
        UNION ALL
        SELECT 'x', 'x', '1', 'timeout', 1, 1, {budget} / 5, 1, now()
        FROM generate_series(1, 5)""",  # noqa: S608
    )

    status = read(chief)

    assert status["problems"] == ["ai_budget_spent", "ai_failing"]
    assert (status["ai_calls"], status["ai_calls_failed"]) == (6, 5)


def test_a_published_recipe_without_vectors_is_a_problem_after_a_while(
    join: Join, published: Published, chief: Browser, factory: Factory, mailbox: Mailbox
) -> None:
    published(join("ada"))
    change(factory, "UPDATE recipes SET published_at = now() - interval '1 hour'")
    change(factory, "UPDATE outbox SET available_at = now()")
    assert read(chief)["problems"] == ["vectors_missing"]

    mailbox.deliver()

    assert read(chief)["problems"] == []


def test_members_cannot_look(join: Join) -> None:
    assert error_code(join("ada").get("/admin/status")) == "forbidden"


def run(settings: Settings, *arguments: str) -> None:
    options = read_arguments(arguments)
    options.run(settings, options)


def test_the_status_command_tells_a_program_that_something_is_wrong(
    feature_settings: Settings, factory: Factory, capsys: pytest.CaptureFixture[str]
) -> None:
    with pytest.raises(SystemExit) as fine:
        run(feature_settings, "status")
    change(factory, "INSERT INTO outbox (kind, payload, failed_at) VALUES ('x', '{}', now())")
    with pytest.raises(SystemExit) as wrong:
        run(feature_settings, "status")

    assert (fine.value.code, wrong.value.code) == (0, 1)
    assert "work_failed" in capsys.readouterr().out


def test_the_operator_helps_someone_who_lost_their_phone(
    join: Join, feature_settings: Settings, factory: Factory, new_browser: Callable[[], Browser]
) -> None:
    ada = join("ada", Role.ADMINISTRATOR)
    ada.post("/me/second-factor", {"password": PASSWORD})
    change(factory, "UPDATE second_factors SET confirmed = true")
    assert error_code(new_browser().sign_in("ada@example.com", PASSWORD)) == "code_required"

    run(feature_settings, "reset-second-factor", "ADA@example.com")

    assert new_browser().sign_in("ada@example.com", PASSWORD).status_code == 200


def test_a_deletion_is_repeated_after_a_restore(
    join: Join,
    feature_settings: Settings,
    scalar: Callable[..., Any],
    capsys: pytest.CaptureFixture[str],
) -> None:
    join("ada")
    number = str(scalar("SELECT id FROM users"))

    run(feature_settings, "erase-account", number)
    run(feature_settings, "erase-account", number)

    assert scalar("SELECT count(*) FROM users") == 0
    assert capsys.readouterr().out.split("\n")[:2] == [f"{number}: erased", f"{number}: not here"]


def test_the_operator_invites_a_whole_table_at_once(
    feature_settings: Settings, capsys: pytest.CaptureFixture[str]
) -> None:
    run(feature_settings, "invite", "--count", "3")

    links = capsys.readouterr().out.split()
    assert len(set(links)) == 3
    assert all("/register#invitation=" in link for link in links)
