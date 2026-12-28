"""Settings of the MCP server, read from the environment."""

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Where the culinary API is. A scoped credential joins it with the first private tool."""

    model_config = SettingsConfigDict(extra="ignore")

    culinary_api_url: str = Field(default="http://localhost:8010", pattern=r"^https?://")
    timeout_seconds: float = Field(default=10, gt=0, le=60)
