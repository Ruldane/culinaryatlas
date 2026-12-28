"""Application settings, read from the environment and validated at startup."""

import re
from decimal import Decimal
from typing import Literal, Self

from pydantic import Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Everything the API and the worker need to start.

    URLs hold credentials, so they are secrets: they never appear in logs or in a repr.
    """

    model_config = SettingsConfigDict(extra="ignore", hide_input_in_errors=True)

    app_env: Literal["development", "test", "production"] = "production"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    database_url: SecretStr
    redis_jobs_url: SecretStr
    dependency_timeout_seconds: int = Field(default=3, ge=1, le=30)
    # The address people see. Links in emails and the origin check rely on it.
    app_base_url: str
    # Files, in any store that speaks S3. Only the API and the worker reach it.
    storage_url: str
    storage_access_key: SecretStr
    storage_secret_key: SecretStr
    storage_bucket: str = "media"
    # Open source model for the search by meaning. Empty: words only. "fake": tests only.
    embeddings_url: str = ""
    embeddings_model: str = "intfloat/multilingual-e5-small"
    # Key of the language model. Empty: the assistant only searches. "fake": tests only.
    anthropic_api_key: SecretStr = SecretStr("")
    ai_model: Literal["claude-opus-5-6", "claude-sonnet-5-6"] = "claude-opus-5-6"
    # Dollars for 24 hours, for the whole site. Beyond, the assistant only searches.
    ai_daily_budget: Decimal = Field(default=Decimal(2), ge=0)
    # Real answers are for administrators until their quality is checked.
    ai_open_to: Literal["administrators", "everyone"] = "administrators"
    # Encrypts the secrets that the server must read again. Losing it turns every second
    # factor off for good, so keep a copy outside the server.
    app_secret_key: SecretStr = SecretStr("development only")
    # Administrators need a second factor. Off on a developer's computer only.
    admin_second_factor: bool = True
    smtp_host: str
    smtp_port: int = 1025
    # "starttls" is usual on port 587, "tls" on port 465.
    smtp_security: Literal["none", "starttls", "tls"] = "none"
    smtp_user: str = ""
    smtp_password: SecretStr = SecretStr("")
    mail_from: str = "Culinary Atlas <hello@culinary-atlas.example>"
    # Above 1 in the browser test stack only, where every visitor shares one address.
    rate_limit_multiplier: int = Field(default=1, ge=1)

    @property
    def uses_https(self) -> bool:
        """Whether the session cookie can be limited to encrypted connections."""
        return self.app_base_url.startswith("https://")

    @field_validator("database_url")
    @classmethod
    def require_psycopg(cls, value: SecretStr) -> SecretStr:
        """Reject other databases early: migrations rely on PostgreSQL features."""
        if not value.get_secret_value().startswith("postgresql+psycopg://"):
            raise ValueError("must start with postgresql+psycopg://")
        return value

    @field_validator("app_base_url")
    @classmethod
    def require_plain_origin(cls, value: str) -> str:
        """Accept a scheme and a host only, because browsers send exactly that."""
        if not re.fullmatch(r"https?://[a-z0-9.-]+(:\d+)?", value):
            raise ValueError("must look like https://example.com, without a path")
        return value

    @model_validator(mode="after")
    def protect_production(self) -> Self:
        """Refuse to serve real people with the settings of a developer."""
        if self.app_env != "production":
            return self
        refused = {
            "app_base_url must use https": not self.uses_https,
            "rate_limit_multiplier must stay 1": self.rate_limit_multiplier != 1,
            "embeddings_url cannot be fake": self.embeddings_url == "fake",
            "anthropic_api_key cannot be fake": self.anthropic_api_key.get_secret_value() == "fake",
            "admin_second_factor must stay on": not self.admin_second_factor,
            "app_secret_key must hold at least 32 characters": len(
                self.app_secret_key.get_secret_value()
            )
            < 32,
            "smtp_security cannot be none": self.smtp_security == "none",
        }
        for reason, found in refused.items():
            if found:
                raise ValueError(f"{reason} in production")
        return self
