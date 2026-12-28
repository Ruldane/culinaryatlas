"""HTTP client of the culinary API, the only system this server talks to."""

import httpx2 as httpx
from pydantic import ValidationError

from culinary_mcp.schemas import ServiceStatus
from culinary_mcp.settings import Settings


class ApiUnavailableError(Exception):
    """The API could not be reached, or its answer cannot be used."""


class CulinaryApi:
    """Calls the API and validates its answers."""

    def __init__(self, settings: Settings, transport: httpx.AsyncBaseTransport | None) -> None:
        self._settings = settings
        self._transport = transport

    async def get_status(self) -> ServiceStatus:
        """Read /ready. Its 503 is an answer: the API runs without one of its services."""
        async with httpx.AsyncClient(
            base_url=self._settings.culinary_api_url,
            timeout=self._settings.timeout_seconds,
            transport=self._transport,
        ) as client:
            try:
                response = await client.get("/ready")
                if response.status_code not in (200, 503):
                    raise ApiUnavailableError
                return ServiceStatus.model_validate_json(response.content)
            except (httpx.HTTPError, ValidationError) as error:
                raise ApiUnavailableError from error
