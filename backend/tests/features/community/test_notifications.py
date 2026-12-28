"""F21: what happened since the last visit."""

from collections.abc import Callable
from typing import Any

from tests.features.browser import Browser
from tests.features.community.conftest import Published, accept_followers, kinds, send
from tests.features.people import Join


def _unread(person: Browser) -> int:
    count = person.get("/me/notifications/unread").json()["count"]
    assert isinstance(count, int)
    return count


def test_people_are_told_once_and_can_mark_everything_read(
    join: Join, published: Published
) -> None:
    ada, bob = join("ada"), join("bob")
    slug = published(ada)
    accept_followers(ada)
    bob.put("/profiles/ada/follow")
    bob.post(f"/recipes/{slug}/comments", {"body": "Good."})
    bob.post(f"/recipes/{slug}/comments", {"body": "Very good."})
    send(bob, "ada", "Hello")
    send(bob, "ada", "Are you there?")

    items = ada.get("/me/notifications").json()["items"]

    assert [item["kind"] for item in items] == ["message", "comment", "follow", "approved"]
    assert items[1]["actor"]["handle"] == "bob"
    assert items[1]["recipe"]["slug"] == slug
    assert "Hello" not in str(items)
    assert _unread(ada) == 4
    ada.post("/me/notifications/read")
    assert _unread(ada) == 0
    bob.post(f"/recipes/{slug}/comments", {"body": "Again."})
    assert _unread(ada) == 1


def test_reading_the_messages_reads_their_notification(join: Join) -> None:
    ada, bob = join("ada"), join("bob")
    accept_followers(ada)
    bob.put("/profiles/ada/follow")
    send(bob, "ada", "Hello")

    ada.post("/conversations/bob/read")

    assert _unread(ada) == 1
    assert [item["read"] for item in ada.get("/me/notifications").json()["items"]] == [True, False]


def test_nobody_is_told_of_their_own_acts_or_of_those_of_others(
    join: Join, published: Published, browser: Browser
) -> None:
    ada, bob = join("ada"), join("bob")
    slug = published(ada)
    ada.post(f"/recipes/{slug}/comments", {"body": "My own."})

    assert kinds(ada) == ["approved"]
    assert kinds(bob) == []
    assert browser.get("/me/notifications").status_code == 401


def test_a_person_refuses_some_kinds(join: Join, published: Published) -> None:
    ada, bob = join("ada"), join("bob")
    slug = published(ada)
    assert ada.patch("/me/community", {"muted": ["comment"]}).json()["muted"] == ["comment"]
    assert ada.patch("/me/community", {"muted": ["moderation"]}).status_code == 422

    bob.post(f"/recipes/{slug}/comments", {"body": "Good."})
    bob.put("/profiles/ada/follow")

    assert kinds(ada) == ["follow", "approved"]


def test_a_returned_recipe_is_told_without_a_public_address(
    join: Join, chief: Browser, write: Callable[..., Any]
) -> None:
    ada = join("ada")
    draft = write(ada)
    ada.post(f"/studio/recipes/{draft['id']}/submit", {"rights_confirmed": True})
    review = chief.get(f"/admin/reviews/{draft['id']}").json()
    chief.post(
        f"/admin/reviews/{draft['id']}/return",
        {"version_id": review["version_id"], "note": "How long?"},
    )

    (item,) = ada.get("/me/notifications").json()["items"]

    assert item["kind"] == "returned"
    assert item["recipe"] == {"id": draft["id"], "slug": None, "title": None}
