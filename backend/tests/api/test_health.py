"""Liveness never depends on other services, readiness always does."""

from fastapi.testclient import TestClient


def test_health_answers_while_dependencies_are_down(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_ready_answers_503_and_names_what_is_down(client: TestClient) -> None:
    response = client.get("/ready")

    assert response.status_code == 503
    assert response.json() == {
        "ready": False,
        "checks": dict.fromkeys(("database", "queue", "storage"), "unavailable"),
    }
