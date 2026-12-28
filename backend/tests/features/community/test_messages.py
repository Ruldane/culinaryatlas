"""F16: private messages between a follower and someone who accepts them."""

from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4

import pytest

from tests.features.browser import Browser, error_code
from tests.features.community.conftest import accept_followers, send
from tests.features.people import Join


@pytest.fixture
def friends(join: Join) -> tuple[Browser, Browser]:
    """Ada accepts the messages of her followers, and Bob follows her."""
    ada, bob = join("ada"), join("bob")
    accept_followers(ada)
    bob.put("/profiles/ada/follow")
    return ada, bob


def _refused(sender: Browser, handle: str) -> bool:
    answer = send(sender, handle, "Hello")
    return answer.status_code == 403 and error_code(answer) == "message_refused"


def _bodies(reader: Browser, handle: str) -> list[str | None]:
    page = reader.get(f"/conversations/{handle}").json()
    return [message["body"] for message in page["messages"]]


def test_a_follower_writes_and_the_cook_answers(friends: tuple[Browser, Browser]) -> None:
    ada, bob = friends
    assert _refused(ada, "bob")

    assert send(bob, "ada", "Which lentils?").json()["mine"] is True
    (waiting,) = ada.get("/conversations").json()["items"]
    assert (waiting["person"]["handle"], waiting["unread"]) == ("bob", 1)
    assert send(ada, "bob", "Green ones.").status_code == 201

    assert _bodies(bob, "ada") == ["Green ones.", "Which lentils?"]
    assert ada.post("/conversations/bob/read").status_code == 204
    assert ada.get("/conversations").json()["items"][0]["unread"] == 0
    assert bob.get("/conversations").json()["items"][0]["unread"] == 1


def test_nobody_receives_messages_before_accepting_them(join: Join) -> None:
    ada, bob, eve = join("ada"), join("bob"), join("eve")
    bob.put("/profiles/ada/follow")
    assert ada.get("/me/community").json() == {"messages_from": "nobody", "muted": []}
    assert _refused(bob, "ada")

    accept_followers(ada)

    assert bob.get("/profiles/ada/relation").json()["may_write"] is True
    assert eve.get("/profiles/ada/relation").json()["may_write"] is False
    assert send(bob, "ada", "Hello").status_code == 201
    assert _refused(eve, "ada")


def test_every_send_checks_the_relation_again(friends: tuple[Browser, Browser]) -> None:
    ada, bob = friends
    send(bob, "ada", "Hello")

    bob.delete("/profiles/ada/follow")
    assert _refused(bob, "ada")
    assert _refused(ada, "bob")
    bob.put("/profiles/ada/follow")
    ada.patch("/me/community", {"messages_from": "nobody"})
    assert _refused(bob, "ada")
    accept_followers(ada)
    ada.put("/me/blocks/bob")
    assert _refused(bob, "ada")

    # What was said stays readable, and the person who blocks no longer sees the conversation.
    page = bob.get("/conversations/ada").json()
    assert (page["may_write"], len(page["messages"])) == (False, 1)
    assert ada.get("/conversations").json()["items"] == []


def test_a_conversation_belongs_to_two_people(
    friends: tuple[Browser, Browser], join: Join, browser: Browser, chief: Browser
) -> None:
    _, bob = friends
    send(bob, "ada", "Between us")

    for stranger in (join("eve"), chief):
        assert stranger.get("/conversations").json()["items"] == []
        assert _bodies(stranger, "ada") == []
        assert _bodies(stranger, "bob") == []
    assert browser.get("/conversations/ada").status_code == 401


def test_the_same_request_twice_is_one_message(friends: tuple[Browser, Browser]) -> None:
    ada, bob = friends
    key = str(uuid4())

    with ThreadPoolExecutor(4) as pool:
        answers = list(pool.map(lambda _: send(bob, "ada", "Hello", key).json()["id"], range(4)))

    assert len(set(answers)) == 1
    assert _bodies(ada, "bob") == ["Hello"]
    assert bob.post("/conversations/ada/messages", {"body": "No key"}).status_code == 422


def test_links_are_limited_more_than_words(friends: tuple[Browser, Browser]) -> None:
    _, bob = friends
    for _ in range(10):
        assert send(bob, "ada", "See https://example.com").status_code == 201

    assert error_code(send(bob, "ada", "See www.example.com")) == "rate_limited"
    assert send(bob, "ada", "Only words").status_code == 201
    first = bob.get("/conversations/ada").json()
    assert first["next_cursor"] is None


def test_a_long_conversation_comes_by_pages(friends: tuple[Browser, Browser]) -> None:
    ada, bob = friends
    for number in range(31):
        send(bob, "ada", f"Message {number}")

    first = ada.get("/conversations/bob").json()
    second = ada.get(f"/conversations/bob?cursor={first['next_cursor']}").json()

    assert first["messages"][0]["body"] == "Message 30"
    assert [message["body"] for message in second["messages"]] == ["Message 0"]
