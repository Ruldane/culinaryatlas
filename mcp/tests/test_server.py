"""What the server says when something is refused or broken."""

import logging
from collections.abc import Callable
from typing import Any

import httpx2 as httpx
import pytest
from mcp import Client

from tests.conftest import TOKEN, FakeApi

READY = {"ready": True, "checks": {"database": "ok", "queue": "ok"}}
Connect = Callable[..., Client]


def refusal(status: int, code: str) -> httpx.Response:
    error = {"code": code, "message": "words of the API, hunter2", "request_id": "r-1"}
    return httpx.Response(status, json={"error": error})


@pytest.mark.anyio
@pytest.mark.parametrize("status", [200, 503])
async def test_reports_the_state_given_by_the_api(
    status: int, connect: Connect, api: FakeApi
) -> None:
    report = READY | {"ready": status == 200}
    api.answer = httpx.Response(status, json=report)
    async with connect(token="") as client:
        result = await client.call_tool("get_service_status", {})

    assert not result.is_error
    assert result.structured_content == report
    assert "Authorization" not in api.requests[0].headers


@pytest.mark.anyio
@pytest.mark.parametrize("tool", ["get_service_status", "list_cuisines"])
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
    tool: str,
    answer: httpx.Response | Exception,
    connect: Connect,
    api: FakeApi,
    caplog: pytest.LogCaptureFixture,
) -> None:
    api.answer = answer
    with caplog.at_level(logging.DEBUG, logger="culinary_mcp"):
        async with connect() as client:
            result = await client.call_tool(tool, {})

    assert result.is_error
    text = str(result.content)
    assert "did not give a usable answer" in text
    assert "hunter2" not in text + caplog.text
    assert TOKEN not in text + caplog.text


@pytest.mark.anyio
@pytest.mark.parametrize(
    ("answer", "words"),
    [
        (refusal(401, "token_invalid"), "wrong, expired or revoked"),
        (refusal(403, "scope_missing"), "does not allow this"),
        (refusal(404, "not_found"), "Nothing public has this name"),
        (refusal(409, "assistant_busy"), "already being written"),
        (refusal(422, "invalid_request"), "refused these values"),
        (refusal(429, "rate_limited"), "Wait a minute"),
        (refusal(500, "internal_error"), "Request r-1"),
    ],
)
async def test_a_refusal_is_explained_in_our_own_words(
    answer: httpx.Response, words: str, connect: Connect, api: FakeApi
) -> None:
    api.answer = answer
    async with connect() as client:
        result = await client.call_tool("get_recipe", {"slug": "lentil-soup"})

    assert result.is_error
    assert words in str(result.content)
    assert "hunter2" not in str(result.content)


@pytest.mark.anyio
async def test_without_a_token_nothing_is_sent(connect: Connect, api: FakeApi) -> None:
    async with connect(token="") as client:
        result = await client.call_tool("search_recipes", {"query": "soup"})

    assert result.is_error
    assert "CULINARY_API_TOKEN" in str(result.content)
    assert api.requests == []


@pytest.mark.anyio
@pytest.mark.parametrize(
    ("tool", "arguments"),
    [
        ("get_recipe", {"slug": "../admin/invitations"}),
        ("get_recipe", {"slug": "soup?x=1"}),
        ("search_recipes", {"limit": 5000}),
        ("search_recipes", {"country": "Morocco"}),
        ("match_ingredients", {"have": []}),
        ("match_ingredients", {"have": ["egg"], "without_groups": ["cats"]}),
        ("request_adaptation", {"slug": "soup", "change": ""}),
        ("get_assistant_run", {"run_id": "../threads"}),
    ],
)
async def test_invalid_arguments_never_reach_the_api(
    tool: str, arguments: dict[str, Any], connect: Connect, api: FakeApi
) -> None:
    async with connect() as client:
        result = await client.call_tool(tool, arguments)

    assert result.is_error
    assert api.requests == []


@pytest.mark.anyio
async def test_an_answer_without_end_is_cut(connect: Connect, api: FakeApi) -> None:
    api.answer = httpx.Response(200, content=b"[" * 5000)
    async with connect(max_answer_bytes=1000) as client:
        result = await client.call_tool("list_cuisines", {})

    assert result.is_error
    assert "too long" in str(result.content)
