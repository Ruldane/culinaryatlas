"""Settings are validated once, at startup."""

import pytest
from pydantic import ValidationError

from app.core.config import Settings

VALID = {
    "app_env": "test",
    "database_url": "postgresql+psycopg://user:hidden-word@db/culinary",
    "redis_jobs_url": "redis://redis:6379/0",
    "app_base_url": "http://localhost:5180",
    "smtp_host": "mail",
    "storage_url": "http://storage:8333",
    "storage_access_key": "key",
    "storage_secret_key": "secret",
}


def test_reads_the_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    for name, value in VALID.items():
        monkeypatch.setenv(name.upper(), value)

    settings = Settings()

    assert settings.app_env == "test"
    assert settings.database_url.get_secret_value() == VALID["database_url"]


@pytest.mark.parametrize("missing", ["database_url", "redis_jobs_url"])
def test_refuses_to_start_without_a_required_service(
    monkeypatch: pytest.MonkeyPatch, missing: str
) -> None:
    for name in VALID:
        monkeypatch.delenv(name.upper(), raising=False)

    with pytest.raises(ValidationError, match=missing):
        Settings(**{key: value for key, value in VALID.items() if key != missing})


def test_refuses_a_database_driver_the_project_does_not_use() -> None:
    with pytest.raises(ValidationError, match="database_url"):
        Settings(**VALID | {"database_url": "sqlite:///local.db"})


@pytest.mark.parametrize("address", ["localhost:5180", "http://site.example/", "http://a b"])
def test_refuses_an_address_that_no_browser_would_send(address: str) -> None:
    with pytest.raises(ValidationError, match="app_base_url"):
        Settings(**VALID | {"app_base_url": address})


@pytest.mark.parametrize(
    ("change", "reason"),
    [
        ({}, "https"),
        ({"app_base_url": "https://site.example", "rate_limit_multiplier": 50}, "multiplier"),
        ({"app_base_url": "https://site.example", "admin_second_factor": False}, "second_factor"),
        ({"app_base_url": "https://site.example"}, "app_secret_key"),
        ({"app_base_url": "https://site.example", "app_secret_key": "x" * 32}, "smtp_security"),
    ],
)
def test_production_refuses_the_settings_of_a_developer(
    change: dict[str, object], reason: str
) -> None:
    with pytest.raises(ValidationError, match=reason):
        Settings(**VALID | {"app_env": "production"} | change)


def test_never_prints_credentials() -> None:
    assert "hidden-word" not in repr(Settings(**VALID))
