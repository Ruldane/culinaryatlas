"""HTTP client of the culinary API, the only system this server talks to."""

import logging
from typing import Any
from uuid import uuid4

import httpx2 as httpx
from mcp.server.mcpserver.exceptions import ToolError
from pydantic import BaseModel, ValidationError

from culinary_mcp.auth import PersonalToken
from culinary_mcp.schemas import ServiceStatus
from culinary_mcp.settings import Settings

logger = logging.getLogger(__name__)

HOW_TO_CONNECT = (
    "This tool needs an access token. Create one on the site, under Your account, "
    "Access for other programs, and set it as CULINARY_API_TOKEN."
)
# Our own words for each refusal: the text of the API never reaches the model.
_REFUSALS = {
    "token_invalid": "The access token is wrong, expired or revoked. Create a new one on the site.",
    "scope_missing": "The access token does not allow this. Create one with the scope it needs.",
    "not_found": (
        "Nothing public has this name, or it is not the person's. "
        "Use a slug or an id that another tool returned."
    ),
    "assistant_busy": "An answer is already being written. Read it with get_assistant_run first.",
    "assistant_off": "The part that writes recipes is not open to this person yet.",
    "too_many_threads": "Too many conversations. The person must delete one on the site.",
    "too_many_dinners": "Too many dinners are planned. The person must delete one on the site.",
    "too_many_postcards": "Too many postcards. The person must delete one on the site.",
    "case_closed": "This round waits for no answer. Read it, or start again with find_lost_dish.",
    "wrong_answers": "Give one answer for each question, in order. It can be an empty text.",
    "model_off": "The part that uses a model is not open to this person yet.",
    "journey_running": "A journey has already started. Read it with get_world_journey.",
    "no_road": "No country has a recipe yet.",
    "not_on_the_road": "The country of this dish is not on the road.",
    "too_many_duels": "Too many duels are open. The person must wait for one to end.",
    "duel_exists": "These two dishes have already met. Read list_duels.",
    "duel_closed": "The vote is over.",
    "cook_both_first": "The person must cook both dishes and have them in their journal first.",
    "too_many_suppers": "The person has ten restaurants. They close an old one on the site first.",
    "ghost_waiting": "A ghost already waits for a name: read it with get_ghost_recipe.",
    "no_ghost": "The person has met every recipe that they can eat.",
    "no_more_clues": "The ghost has given every clue.",
    "too_many_capsules": "The person has fifty capsules. They delete an old one on the site first.",
    "basket_empty": "None of these recipes can be read any more.",
    "day_full": "This day has too many meals.",
    "too_many_lists": "The person has too many shopping lists. They delete one on the site first.",
    "list_full": "This list has too many lines.",
    "pantry_full": "The pantry holds too many different things.",
    "journal_full": "The journal holds too many dishes.",
    "too_many_shops": "The person has ten shops. They take one out on the site first.",
    "too_many_prices": "This shop has too many prices.",
    "source_needed": "Give the page that shows each price.",
    "prices_known": "Every food of this basket has a price. Read estimate_basket.",
    "no_home": "The person shares no home yet. They start one on the site, under Our home.",
    "vote_open": "Another vote of the home is open. Read list_dinner_votes.",
    "vote_closed": "The vote is over.",
    "no_dishes": "The site did not find enough dishes. Give two to four slugs.",
    "nothing_to_save": "There is no recipe to keep. Read the answer first.",
    "invalid_request": "The API refused these values.",
}


class CulinaryApi:
    """Calls the API, validates its answers and explains its refusals."""

    def __init__(self, settings: Settings, transport: httpx.AsyncBaseTransport | None) -> None:
        self._settings = settings
        self._transport = transport

    async def get_status(self) -> ServiceStatus:
        """Read /ready. Its 503 is an answer: the API runs without one of its services."""
        status, content = await self._send("GET", "/ready", {}, None, None)
        return self._read(ServiceStatus, content if status in (200, 503) else b"", "/ready")

    async def get[Answer: BaseModel](
        self, answer: type[Answer], path: str, params: dict[str, Any] | None = None
    ) -> Answer:
        """Read something for the person behind the token."""
        return await self._call(answer, "GET", path, params or {}, None)

    async def post[Answer: BaseModel](
        self, answer: type[Answer], path: str, body: dict[str, Any]
    ) -> Answer:
        """Ask for something to be done for the person behind the token."""
        return await self._call(answer, "POST", path, {}, body)

    async def patch[Answer: BaseModel](
        self, answer: type[Answer], path: str, body: dict[str, Any]
    ) -> Answer:
        """Change something of the person."""
        return await self._call(answer, "PATCH", path, {}, body)

    async def put(self, path: str) -> None:
        """Set something of the person. The answer is empty."""
        await self._ask("PUT", path, {}, None)

    async def _call[Answer: BaseModel](
        self,
        answer: type[Answer],
        method: str,
        path: str,
        params: dict[str, Any],
        body: dict[str, Any] | None,
    ) -> Answer:
        return self._read(answer, await self._ask(method, path, params, body), path)

    async def _ask(
        self, method: str, path: str, params: dict[str, Any], body: dict[str, Any] | None
    ) -> bytes:
        token = self._settings.culinary_api_token
        if not token.get_secret_value():
            raise ToolError(HOW_TO_CONNECT)
        path = f"/api/v1{path}"
        known = {name: value for name, value in params.items() if value not in (None, [])}
        status, content = await self._send(method, path, known, body, PersonalToken(token))
        if status >= httpx.codes.BAD_REQUEST:
            raise ToolError(_explain(status, content))
        return content

    async def _send(
        self,
        method: str,
        path: str,
        params: dict[str, Any],
        body: dict[str, Any] | None,
        auth: PersonalToken | None,
    ) -> tuple[int, bytes]:
        request_id = uuid4().hex
        headers = {"X-Request-ID": request_id, "Idempotency-Key": str(uuid4())}
        try:
            async with (
                httpx.AsyncClient(
                    base_url=self._settings.culinary_api_url,
                    timeout=self._settings.timeout_seconds,
                    transport=self._transport,
                ) as client,
                client.stream(
                    method, path, params=params, json=body, headers=headers, auth=auth
                ) as response,
            ):
                content = b""
                async for chunk in response.aiter_bytes():
                    content += chunk
                    if len(content) > self._settings.max_answer_bytes:
                        logger.warning("Answer too long, request %s", request_id)
                        raise ToolError("The answer is too long. Ask for less.")
                return response.status_code, content
        except httpx.HTTPError as error:
            # The cause can hold an address or a secret, so only its type is kept.
            logger.warning("No answer (%s), request %s", type(error).__name__, request_id)
            raise _unavailable() from None

    def _read[Answer: BaseModel](self, answer: type[Answer], content: bytes, path: str) -> Answer:
        try:
            return answer.model_validate_json(
                content, context={"site": self._settings.culinary_site_url.rstrip("/")}
            )
        except ValidationError:
            logger.warning("Unusable answer from %s", path)
            raise _unavailable() from None


class _Refusal(BaseModel):
    code: str
    request_id: str | None = None


class _RefusalEnvelope(BaseModel):
    error: _Refusal


def _unavailable() -> ToolError:
    return ToolError("The culinary API did not give a usable answer. Try again later.")


def _explain(status: int, content: bytes) -> str:
    if status == httpx.codes.TOO_MANY_REQUESTS:
        return "Too many requests. Wait a minute before the next one."
    try:
        refusal = _RefusalEnvelope.model_validate_json(content).error
    except ValidationError:
        return str(_unavailable())
    text = _REFUSALS.get(refusal.code)
    if text:
        return text
    return (
        f"{_unavailable()} Request {refusal.request_id}."
        if refusal.request_id
        else str(_unavailable())
    )
