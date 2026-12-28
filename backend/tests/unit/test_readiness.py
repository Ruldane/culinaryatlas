"""Readiness reports each dependency without leaking why it failed."""

import pytest

from app.core.readiness import check_readiness


def healthy() -> None:
    return None


def broken() -> None:
    raise ConnectionError("password=secret host=db")


def test_is_ready_when_every_dependency_answers() -> None:
    report = check_readiness({"database": healthy, "queue": healthy})

    assert report.ready is True
    assert report.checks == {"database": "ok", "queue": "ok"}


def test_names_the_failing_dependency_and_still_checks_the_others() -> None:
    report = check_readiness({"database": broken, "queue": healthy})

    assert report.ready is False
    assert report.checks == {"database": "unavailable", "queue": "ok"}


def test_logs_the_error_type_but_not_its_text(caplog: pytest.LogCaptureFixture) -> None:
    report = check_readiness({"database": broken})

    assert "ConnectionError" in caplog.text
    assert "secret" not in caplog.text + report.model_dump_json()
