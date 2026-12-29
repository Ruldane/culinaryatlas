"""The server as an MCP client starts it: a child process that talks over stdio."""

import os
import sys

import pytest
from mcp import Client
from mcp.client.stdio import StdioServerParameters, stdio_client

from tests.test_server import TOOLS


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


@pytest.mark.anyio
async def test_starts_and_answers_over_stdio() -> None:
    parameters = StdioServerParameters(
        command=sys.executable,
        args=["-m", "culinary_mcp.server"],
        env=os.environ | {"CULINARY_API_URL": "http://127.0.0.1:1"},
    )
    async with Client(stdio_client(parameters)) as client:
        assert {tool.name for tool in (await client.list_tools()).tools} == TOOLS
        assert (await client.call_tool("get_service_status", {})).is_error
