"""Readiness against the real services."""

from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app


def test_ready_when_database_and_queue_answer(service_settings: Settings) -> None:
    with TestClient(create_app(service_settings)) as client:
        response = client.get("/ready")

    assert response.status_code == 200
    assert response.json() == {"ready": True, "checks": {"database": "ok", "queue": "ok"}}
