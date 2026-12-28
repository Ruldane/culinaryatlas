"""The server, driven by a real MCP client. Only the HTTP answers of the API are fake."""

import httpx2 as httpx
import pytest
from mcp import Client

from culinary_mcp.server import create_server
from culinary_mcp.settings import Settings

SETTINGS = Settings(culinary_api_url="http://api.test")
READY = {"ready": True, "checks": {"database": "ok", "queue": "ok"}}


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


def client_for(answer: httpx.Response | Exception) -> Client:
    def handle(request: httpx.Request) -> httpx.Response:
        assert request.url == "http://api.test/ready"
        if isinstance(answer, Exception):
            raise answer
        return answer

    return Client(create_server(SETTINGS, httpx.MockTransport(handle)))


@pytest.mark.anyio
async def test_exposes_only_the_agreed_tools() -> None:
    async with client_for(httpx.Response(200, json=READY)) as client:
        tools = (await client.list_tools()).tools

    assert [tool.name for tool in tools] == ["get_service_status"]
    assert tools[0].annotations is not None
    assert tools[0].annotations.read_only_hint is True


@pytest.mark.anyio
@pytest.mark.parametrize("status", [200, 503])
async def test_reports_the_state_given_by_the_api(status: int) -> None:
    report = READY | {"ready": status == 200}
    async with client_for(httpx.Response(status, json=report)) as client:
        result = await client.call_tool("get_service_status", {})

    assert not result.is_error
    assert result.structured_content == report


@pytest.mark.anyio
@pytest.mark.parametrize(
    "answer",
    [
        httpx.ConnectError("refused by http://api.test with password hunter2"),
        httpx.ReadTimeout("too slow, hunter2"),
        httpx.Response(500, text="Traceback: hunter2"),
        httpx.Response(200, text="not json, hunter2"),
        httpx.Response(200, json={"unexpected": "hunter2"}),
    ],
)
async def test_a_failure_is_a_clear_error_without_its_cause(
    answer: httpx.Response | Exception,
) -> None:
    async with client_for(answer) as client:
        result = await client.call_tool("get_service_status", {})

    assert result.is_error
    text = str(result.content)
    assert "did not give a usable answer" in text
    assert "hunter2" not in text
