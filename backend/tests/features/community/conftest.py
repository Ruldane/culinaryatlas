from collections.abc import Callable
from typing import Any
from uuid import uuid4

import pytest

from app.modules.accounts.models import Role
from tests.features.browser import Browser
from tests.features.people import Join
from tests.features.studio.conftest import approve, submit, write

__all__ = ["write"]

Published = Callable[..., str]


@pytest.fixture
def chief(join: Join) -> Browser:
    return join("chief", Role.ADMINISTRATOR)


@pytest.fixture
def published(write: Callable[..., Any], chief: Browser) -> Published:
    """Publish a recipe of a cook, and return its address."""

    def run(cook: Browser, title: str = "Lentils of the week") -> str:
        draft = write(cook, title=title)
        submit(cook, draft)
        assert approve(chief, draft).status_code == 204
        slug = cook.get(f"/studio/recipes/{draft['id']}").json()["slug"]
        assert isinstance(slug, str)
        return slug

    return run


def send(sender: Browser, handle: str, body: str, key: str | None = None) -> Any:  # noqa: ANN401
    return sender.post(
        f"/conversations/{handle}/messages",
        {"body": body},
        headers={"Idempotency-Key": key or str(uuid4())},
    )


def accept_followers(person: Browser) -> None:
    answer = person.patch("/me/community", {"messages_from": "followers"})
    assert answer.status_code == 200, answer.text


def kinds(person: Browser) -> list[str]:
    """Return the kinds of the notifications, the latest first."""
    return [item["kind"] for item in person.get("/me/notifications").json()["items"]]
