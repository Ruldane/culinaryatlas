"""F48 and F49 over MCP: who shares the kitchen, and what they want to eat."""

import json
from typing import Any

import httpx2 as httpx
import pytest

from tests.conftest import FakeApi
from tests.test_tools import SUMMARY, Connect, use

ID = "0198c0de-0000-7000-8000-000000000049"
MATE = {
    "handle": "bob",
    "display_name": "Bob",
    "you": False,
    "joined_at": "2026-12-29T10:00:00Z",
}
VOTE: dict[str, Any] = {
    "id": ID,
    "day": "2027-01-05",
    "started_by": "Bob",
    "yours": False,
    "closes_at": "2027-01-05T17:00:00Z",
    "open": True,
    "dishes": [{"recipe": SUMMARY, "votes": None, "left_out": ["milk"]}],
    "voted": 1,
    "members": 2,
    "mine": None,
    "winner": None,
}


@pytest.mark.anyio
async def test_says_who_shares_the_kitchen(connect: Connect, api: FakeApi) -> None:
    home = {"name": "Rue des Lilas", "members": [MATE], "link_until": None}
    api.answer = httpx.Response(200, json={"home": home})

    seen = (await use(connect, "get_home", {}))["home"]

    assert (seen["name"], seen["members"][0]["display_name"]) == ("Rue des Lilas", "Bob")


@pytest.mark.anyio
async def test_a_person_alone_has_no_home(connect: Connect, api: FakeApi) -> None:
    api.answer = httpx.Response(200, json={"home": None})

    assert (await use(connect, "get_home", {}))["home"] is None


@pytest.mark.anyio
async def test_asks_the_home_what_to_eat(connect: Connect, api: FakeApi) -> None:
    api.answer = httpx.Response(201, json=VOTE)

    vote = await use(connect, "start_dinner_vote", {"day": "2027-01-05", "minutes": 60})

    assert (vote["open"], vote["dishes"][0]["left_out"]) == (True, ["milk"])
    sent = json.loads(api.requests[0].content)
    assert sent == {"slugs": [], "day": "2027-01-05", "minutes": 60}


@pytest.mark.anyio
async def test_a_voice_goes_to_the_vote(connect: Connect, api: FakeApi) -> None:
    api.answer = httpx.Response(200, json=VOTE | {"mine": "lentil-soup"})

    seen = await use(connect, "vote_for_dinner", {"vote_id": ID, "slug": "lentil-soup"})

    assert seen["mine"] == "lentil-soup"
    assert api.requests[0].url.path.endswith(f"/home/votes/{ID}/ballot")


@pytest.mark.anyio
async def test_reads_the_votes(connect: Connect, api: FakeApi) -> None:
    api.answer = httpx.Response(200, json={"items": [VOTE]})

    (vote,) = (await use(connect, "list_dinner_votes", {}))["items"]

    assert (vote["voted"], vote["members"], vote["winner"]) == (1, 2, None)
