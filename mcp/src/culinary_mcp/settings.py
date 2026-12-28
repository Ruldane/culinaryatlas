"""Settings of the MCP server, read from the environment."""

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Where the culinary API is, and the access token of the person."""

    model_config = SettingsConfigDict(extra="ignore", hide_input_in_errors=True)

    culinary_api_url: str = Field(default="http://localhost:8010", pattern=r"^https?://")
    # Where a person reads the recipes, for the links in the answers.
    culinary_site_url: str = Field(default="http://localhost:5180", pattern=r"^https?://")
    culinary_api_token: SecretStr = SecretStr("")
    timeout_seconds: float = Field(default=10, gt=0, le=60)
    max_answer_bytes: int = Field(default=400_000, gt=0)
