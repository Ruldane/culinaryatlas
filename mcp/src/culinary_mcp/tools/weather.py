"""Tools of the weather."""

from typing import Annotated, Literal

from mcp.server import MCPServer
from pydantic import Field

from culinary_mcp.answers.weather import WeatherPlate
from culinary_mcp.api_client import CulinaryApi
from culinary_mcp.tools.annotations import READS


def add_weather(server: MCPServer, api: CulinaryApi) -> None:
    """Register the tools."""

    @server.tool(annotations=READS)
    async def cook_for_weather(
        temperature: Annotated[int, Field(ge=-40, le=50, description="In Celsius.")],
        sky: Literal["sun", "clouds", "rain", "snow"],
        month: Annotated[int, Field(ge=1, le=12)],
    ) -> WeatherPlate:
        """Find what people cook in the countries where this month is usually like that.

        The site asks no weather service: say the weather of the person yourself, or ask them.
        """
        query = {"temperature": temperature, "sky": sky, "month": month}
        return await api.get(WeatherPlate, "/weather", query)
