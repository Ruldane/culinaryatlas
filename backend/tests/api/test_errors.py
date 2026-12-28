"""Every error has the same shape: stable code, safe message, request ID."""

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient


def test_unknown_path_uses_the_error_envelope(client: TestClient) -> None:
    response = client.get("/api/v1/nothing-here")

    assert response.status_code == 404
    error = response.json()["error"]
    assert error["code"] == "not_found"
    assert error["request_id"] == response.headers["x-request-id"]


def test_invalid_input_names_the_field_without_echoing_the_value(
    app: FastAPI, client: TestClient
) -> None:
    @app.get("/double")
    def double(number: int) -> int:
        return number * 2

    response = client.get("/double", params={"number": "my-secret"})

    assert response.status_code == 422
    error = response.json()["error"]
    assert error["code"] == "invalid_request"
    assert error["fields"] == ["query.number"]
    assert "my-secret" not in response.text


def test_unexpected_failure_hides_its_cause(app: FastAPI, client: TestClient) -> None:
    @app.get("/explode")
    def explode() -> None:
        raise RuntimeError("database password is hunter2")

    response = client.get("/explode")

    assert response.status_code == 500
    assert response.json()["error"]["code"] == "internal_error"
    assert response.json()["error"]["request_id"] == response.headers["x-request-id"]
    assert "hunter2" not in response.text


def test_keeps_a_valid_incoming_request_id(client: TestClient) -> None:
    response = client.get("/health", headers={"X-Request-ID": "trace-42"})

    assert response.headers["x-request-id"] == "trace-42"


@pytest.mark.parametrize("value", ["bad id with spaces", "x" * 65, '{"a":1}'])
def test_replaces_an_unsafe_incoming_request_id(client: TestClient, value: str) -> None:
    response = client.get("/health", headers={"X-Request-ID": value})

    assert response.headers["x-request-id"] != value
    assert len(response.headers["x-request-id"]) == 32
