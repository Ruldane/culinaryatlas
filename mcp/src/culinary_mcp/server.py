"""MCP entry point over stdio: `python -m culinary_mcp.server`.

The server holds no business rule and no database access. Each tool calls the API, which
checks the permissions again.
"""

import httpx2 as httpx
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

from culinary_mcp.api_client import ApiUnavailableError, CulinaryApi
from culinary_mcp.schemas import ServiceStatus
from culinary_mcp.settings import Settings


def create_server(
    settings: Settings, transport: httpx.AsyncBaseTransport | None = None
) -> MCPServer:
    """Build the server. Tests replace the HTTP transport."""
    api = CulinaryApi(settings, transport)
    server = MCPServer("culinary")

    @server.tool(annotations=ToolAnnotations(read_only_hint=True, open_world_hint=False))
    async def get_service_status() -> ServiceStatus:
        """Tell whether the culinary platform is running, and which of its services are down."""
        try:
            return await api.get_status()
        except ApiUnavailableError:
            # The cause can hold an address or a stack trace, so the client never sees it.
            raise ToolError("The culinary API did not give a usable answer.") from None

    return server


def main() -> None:
    """Serve one client over standard input and output."""
    create_server(Settings()).run()


if __name__ == "__main__":
    main()
