"""Claude, through the official library of Anthropic."""

import base64
import json
import logging
from time import monotonic
from typing import Any

import anthropic
import httpx2
from anthropic.types.beta import (
    BetaContentBlockParam,
    BetaMessage,
    BetaMessageParam,
    BetaWebSearchTool20260318Param,
)
from pydantic import BaseModel, ValidationError

from app.ai.prompts import read_prompt
from app.ai.providers.base import ModelError, Reply, Task, Usage, Web

logger = logging.getLogger(__name__)

# When the first model declines a harmless request, the API may ask another one.
FALLBACK = "server-side-fallback-2026-07-01"
# A long search stops in the middle, and goes on when it is sent back.
MOST_CALLS = 3


def _write(data: dict[str, Any], image: bytes | None) -> str | list[BetaContentBlockParam]:
    text = json.dumps(data, ensure_ascii=False)
    if image is None:
        return text
    encoded = base64.b64encode(image).decode()
    return [
        {
            "type": "image",
            "source": {"type": "base64", "media_type": "image/webp", "data": encoded},
        },
        {"type": "text", "text": text},
    ]


def _search_tool(web: Web) -> BetaWebSearchTool20260318Param:
    return {
        "type": "web_search_20260318",
        "name": "web_search",
        "max_uses": web.most_searches,
        "user_location": {"type": "approximate", "country": web.country},
        # Without code in between, so that the answer holds every page that was seen.
        "allowed_callers": ["direct"],
    }


def _count(message: BetaMessage) -> Usage:
    used = message.usage
    return Usage(
        model=message.model,
        input_tokens=used.input_tokens,
        output_tokens=used.output_tokens,
        cache_read_tokens=used.cache_read_input_tokens or 0,
        cache_write_tokens=used.cache_creation_input_tokens or 0,
        web_searches=used.server_tool_use.web_search_requests if used.server_tool_use else 0,
    )


def _pages(message: BetaMessage) -> set[str]:
    return {
        page.url
        for block in message.content
        if block.type == "web_search_tool_result" and isinstance(block.content, list)
        for page in block.content
    }


class Claude:
    """Sends the data of one task, and nothing that names the person."""

    def __init__(self, key: str, model: str, http_client: httpx2.Client | None = None) -> None:
        self.name = model
        self._client = anthropic.Anthropic(api_key=key, http_client=http_client)

    def answer[Output: BaseModel](
        self, task: Task[Output], data: dict[str, Any], seconds: float, image: bytes | None = None
    ) -> Reply[Output]:
        """Ask once, and once more if the network or the service fails."""
        messages: list[BetaMessageParam] = [{"role": "user", "content": _write(data, image)}]
        if task.web is None:
            message = self._send(task, messages, seconds / 2, retries=1)
            return self._read(task, message, _count(message))
        end = monotonic() + seconds
        usage, sources = None, set[str]()
        for _ in range(MOST_CALLS):
            try:
                # Never sent twice: a search that was cut may already be paid.
                message = self._send(task, messages, max(end - monotonic(), 1), retries=0)
            except ModelError as error:
                raise ModelError(error.code, usage) from error
            usage = usage + _count(message) if usage else _count(message)
            sources |= _pages(message)
            if message.stop_reason != "pause_turn":
                break
            messages.append({"role": "assistant", "content": message.content})
        return self._read(task, message, usage or _count(message), frozenset(sources))

    def _send(
        self, task: Task[Any], messages: list[BetaMessageParam], seconds: float, *, retries: int
    ) -> BetaMessage:
        client = self._client.with_options(timeout=seconds, max_retries=retries)
        try:
            return client.beta.messages.create(
                model=self.name,
                max_tokens=task.max_tokens,
                # The same for everyone, so that the service can keep it ready.
                system=[
                    {
                        "type": "text",
                        "text": read_prompt(task.name).text,
                        "cache_control": {"type": "ephemeral"},
                    }
                ],
                messages=messages,
                output_config={
                    "effort": task.effort,
                    "format": {
                        "type": "json_schema",
                        "schema": anthropic.transform_schema(task.output),
                    },
                },
                tools=[_search_tool(task.web)] if task.web else anthropic.omit,
                betas=[FALLBACK],
                fallbacks="default",
            )
        except anthropic.APIError as error:
            # Only the type: the text of an error can repeat the request.
            logger.warning("Claude does not answer (%s)", type(error).__name__)
            raise ModelError("model_unavailable") from error

    def _read[Output: BaseModel](
        self,
        task: Task[Output],
        message: BetaMessage,
        usage: Usage,
        sources: frozenset[str] = frozenset(),
    ) -> Reply[Output]:
        if message.stop_reason == "refusal":
            raise ModelError("model_refused", usage)
        texts = [block.text for block in message.content if block.type == "text"]
        # Around a search the model also writes notes. The answer comes last.
        text = "".join(texts[-1:] if task.web else texts)
        try:
            if message.stop_reason != "end_turn":
                raise ValueError(message.stop_reason)
            return Reply(task.output.model_validate_json(text), usage, sources)
        except (ValidationError, ValueError) as error:
            logger.warning("Unusable answer to %s (%s)", task.name, message.stop_reason)
            raise ModelError("model_invalid", usage) from error
