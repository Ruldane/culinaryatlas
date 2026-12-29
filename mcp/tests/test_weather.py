"""F43 over MCP: what people cook under the same sky."""

import httpx2 as httpx
import pytest

from tests.conftest import FakeApi
from tests.test_tools import SUMMARY, Connect, use


@pytest.mark.anyio
async def test_a_weather_leads_to_dishes(connect: Connect, api: FakeApi) -> None:
    country = {"code": "NO", "name": "Norway", "temperature": -6, "rain": 107}
    answer = {
        "countries": [country | {"recipes": [SUMMARY]}],
        "source": "CRU TS",
        "credit": "Climatic Research Unit",
        "license": "https://example.org",
    }
    api.answer = httpx.Response(200, json=answer)

    seen = await use(connect, "cook_for_weather", {"temperature": -4, "sky": "snow", "month": 1})

    assert seen["countries"][0]["name"] == "Norway"
    assert dict(api.requests[0].url.params) == {"temperature": "-4", "sky": "snow", "month": "1"}
