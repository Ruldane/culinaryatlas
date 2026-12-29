"""F40 over MCP: the dish of a memory."""

import json
from typing import Any

import httpx2 as httpx
import pytest

from tests.conftest import FakeApi
from tests.test_tools import SUMMARY, Connect, use

ID = "0198c0de-0000-7000-8000-000000000009"
ROUND: dict[str, Any] = {
    "id": ID,
    "status": "queued",
    "error": None,
    "round": 1,
    "memory": "A red soup at my grandmother's.",
    "clues": [],
    "answer": None,
}


@pytest.mark.anyio
async def test_the_words_of_the_person_travel_as_they_are(connect: Connect, api: FakeApi) -> None:
    api.answer = httpx.Response(202, json=ROUND)

    told = await use(connect, "find_lost_dish", {"memory": ROUND["memory"]})
    await use(connect, "answer_lost_dish", {"round_id": ID, "answers": ["With lemon", ""]})

    assert told["answer"] is None
    assert json.loads(api.requests[0].content) == {"memory": ROUND["memory"]}
    assert api.requests[1].url.path.endswith(f"/assistant/memories/{ID}/answers")
    assert json.loads(api.requests[1].content) == {"answers": ["With lemon", ""]}


@pytest.mark.anyio
async def test_a_guess_keeps_its_doubt(connect: Connect, api: FakeApi) -> None:
    guess = {
        "name": "Mercimek",
        "country": "TR",
        "why": "Red and with lemon.",
        "confidence": "possible",
        "recipe": SUMMARY,
    }
    answer = {"message": "A lead.", "questions": ["Was it hot?"], "guesses": [guess]}
    api.answer = httpx.Response(200, json=ROUND | {"status": "succeeded", "answer": answer})

    found = await use(connect, "get_lost_dish", {"round_id": ID})

    assert found["answer"]["guesses"][0]["confidence"] == "possible"
    assert found["answer"]["guesses"][0]["recipe"]["link"].endswith("/recipes/lentil-soup")
