"""A real MCP client, connected to the server. Only the HTTP answers of the API are fake."""

from collections.abc import Callable

import httpx2 as httpx
import pytest
from mcp import Client

from culinary_mcp.server import create_server
from culinary_mcp.settings import Settings

TOKEN = "culinary_test_token"  # noqa: S105


class FakeApi:
    """Gives one answer, and keeps what it received."""

    def __init__(self) -> None:
        self.answer: httpx.Response | Exception = httpx.Response(500)
        self.requests: list[httpx.Request] = []

    def handle(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        if isinstance(self.answer, Exception):
            raise self.answer
        return self.answer


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


@pytest.fixture
def api() -> FakeApi:
    return FakeApi()


@pytest.fixture
def connect(api: FakeApi) -> Callable[..., Client]:
    def create(token: str = TOKEN, **changes: object) -> Client:
        values = {
            "culinary_api_url": "http://api.test",
            "culinary_site_url": "http://site.test",
            "culinary_api_token": token,
        }
        settings = Settings.model_validate(values | changes)
        return Client(create_server(settings, httpx.MockTransport(api.handle)))

    return create
