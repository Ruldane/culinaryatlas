"""F42 over MCP: two versions of one dish, and a vote."""

import json
from typing import Any

import httpx2 as httpx
import pytest

from tests.conftest import FakeApi
from tests.test_tools import SUMMARY, Connect, use

ID = "0198c0de-0000-7000-8000-000000000008"
DUEL: dict[str, Any] = {
    "id": ID,
    "left": {"recipe": SUMMARY, "cooked": True, "votes": None},
    "right": {"recipe": SUMMARY | {"slug": "harira"}, "cooked": True, "votes": None},
    "closes_on": "2027-03-01",
    "closed": False,
    "voters": 4,
    "my_vote": None,
    "can_vote": True,
    "can_withdraw": True,
}


@pytest.mark.anyio
async def test_the_score_is_hidden_before_the_vote(connect: Connect, api: FakeApi) -> None:
    api.answer = httpx.Response(200, json={"items": [DUEL]})

    (duel,) = (await use(connect, "list_duels", {}))["items"]

    assert (duel["voters"], duel["left"]["votes"], duel["can_vote"]) == (4, None, True)


@pytest.mark.anyio
async def test_a_duel_starts_between_two_dishes(connect: Connect, api: FakeApi) -> None:
    api.answer = httpx.Response(201, json=DUEL)
    asked = {"left": "lentil-soup", "right": "harira", "closes_on": "2027-03-01"}

    assert (await use(connect, "start_duel", asked))["id"] == ID
    assert json.loads(api.requests[0].content) == asked


@pytest.mark.anyio
async def test_a_vote_goes_to_the_duel(connect: Connect, api: FakeApi) -> None:
    api.answer = httpx.Response(200, json=DUEL | {"my_vote": "harira"})

    made = await use(connect, "vote_in_duel", {"duel_id": ID, "slug": "harira"})

    assert made["my_vote"] == "harira"
    assert api.requests[0].url.path.endswith(f"/duels/{ID}/vote")
