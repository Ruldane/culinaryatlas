"""Background work written with the change that asks for it."""

from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from typing import Any

import pytest
from sqlalchemy import text
from sqlalchemy.orm import Session, sessionmaker

from app.core.retry import TryLaterError
from app.modules.outbox import service
from app.modules.outbox.service import (
    MAX_ATTEMPTS,
    enqueue,
    process_outbox,
)
from tests.features.browser import Browser
from tests.features.mailbox import Mailbox

Scalar = Callable[..., Any]
Factory = sessionmaker[Session]


def add(factory: Factory, count: int = 1) -> None:
    with factory.begin() as db:
        for number in range(count):
            enqueue(db, "test.count", {"number": number})


def test_work_is_forgotten_with_the_change_that_failed(factory: Factory, scalar: Scalar) -> None:
    with factory() as db:
        enqueue(db, "test.count", {})
        db.flush()
        db.rollback()

    assert scalar("SELECT count(*) FROM outbox") == 0


def test_two_workers_never_do_the_same_work(factory: Factory, scalar: Scalar) -> None:
    add(factory, 20)
    seen: list[int] = []
    handlers = {"test.count": lambda payload: seen.append(payload["number"])}

    with ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda _: process_outbox(factory, handlers), range(4)))

    assert sorted(seen) == list(range(20))
    assert scalar("SELECT count(*) FROM outbox") == 0


def test_a_failure_is_tried_later_without_blocking_the_rest(
    browser: Browser, factory: Factory, mailbox: Mailbox, scalar: Scalar, db: Session
) -> None:
    add(factory)
    mailbox.broken = True
    assert mailbox.deliver() == []
    assert scalar("SELECT attempts FROM outbox") == 1
    assert scalar("SELECT available_at > now() FROM outbox")
    # The reason is kept by name only: its text may hold an address.
    assert scalar("SELECT last_error FROM outbox") == "KeyError"


def test_work_that_always_fails_is_set_aside(factory: Factory, scalar: Scalar, db: Session) -> None:
    add(factory)
    calls = []

    def fail(payload: dict[str, Any]) -> None:
        calls.append(payload)
        raise RuntimeError("private detail")

    for _ in range(MAX_ATTEMPTS + 2):
        process_outbox(factory, {"test.count": fail})
        db.execute(text("UPDATE outbox SET available_at = now() - interval '1 second'"))
        db.commit()

    assert len(calls) == MAX_ATTEMPTS
    assert scalar("SELECT failed_at IS NOT NULL FROM outbox")
    assert scalar("SELECT last_error FROM outbox") == "RuntimeError"


def test_no_new_work_starts_when_the_time_is_over(
    factory: Factory, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(service, "LONGEST_RUN_SECONDS", 0)
    with factory.begin() as db:
        enqueue(db, "test.count", {})

    assert process_outbox(factory, {"test.count": lambda _: None}) == 0


def test_all_the_work_of_a_kind_waits_as_long_as_asked(factory: Factory, scalar: Scalar) -> None:
    add(factory, 3)
    calls = []

    def fail(payload: dict[str, Any]) -> None:
        calls.append(payload)
        raise TryLaterError("slow down", seconds=600)

    process_outbox(factory, {"test.count": fail})

    assert len(calls) == 1
    assert scalar("SELECT min(available_at) > now() + interval '9 minutes' FROM outbox")
