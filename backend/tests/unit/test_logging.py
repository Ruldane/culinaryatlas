"""Logs are one JSON object per line and carry the request ID."""

import json
import logging
import sys

import pytest

from app.core.logging import JsonFormatter, configure_logging
from app.core.request_id import request_id_var


def make_record(message: str) -> logging.LogRecord:
    return logging.LogRecord("app.test", logging.WARNING, __file__, 1, message, None, None)


def test_formats_a_record_as_one_json_line() -> None:
    line = JsonFormatter().format(make_record("two\nlines"))

    assert "\n" not in line
    data = json.loads(line)
    assert data["level"] == "WARNING"
    assert data["logger"] == "app.test"
    assert data["message"] == "two\nlines"
    assert "request_id" not in data


def test_adds_the_current_request_id() -> None:
    token = request_id_var.set("req-1")
    try:
        data = json.loads(JsonFormatter().format(make_record("hello")))
    finally:
        request_id_var.reset(token)

    assert data["request_id"] == "req-1"


def test_keeps_the_traceback_on_the_same_line() -> None:
    record = make_record("failed")
    try:
        raise ValueError("boom")
    except ValueError:
        record.exc_info = sys.exc_info()

    line = JsonFormatter().format(record)

    assert "\n" not in line
    assert "ValueError: boom" in json.loads(line)["exception"]


def test_takes_over_the_plain_text_logs_of_the_web_server(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # Undo the global change after the test.
    monkeypatch.setattr(logging.getLogger(), "handlers", [])
    access = logging.getLogger("uvicorn.access")
    monkeypatch.setattr(access, "handlers", [logging.StreamHandler()])
    monkeypatch.setattr(access, "propagate", False)

    configure_logging("INFO")
    access.info("GET /ready")

    lines = capsys.readouterr().err.splitlines()
    assert [json.loads(line)["message"] for line in lines] == ["GET /ready"]
