"""F46: words and a voice for a later day."""

from datetime import timedelta
from typing import Any

import pytest
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.modules.capsules.service import announce
from app.modules.household.pantry import today
from tests.features.browser import Browser, error_code
from tests.features.catalog.recipes import AddRecipe
from tests.features.community.conftest import kinds
from tests.features.people import Join

MINE = "/me/capsules"
HELD = "/capsules/held"
WORDS = "Add the lemon at the very end."
VOICE = b"OggS" + b"\x00" * 64


def seal(person: Browser, **changes: Any) -> Any:  # noqa: ANN401
    day = (today() + timedelta(days=400)).isoformat()
    return person.post(MINE, {"to": "Rose", "words": WORDS, "opens_on": day} | changes)


def send_voice(person: Browser, path: str, content: bytes = VOICE) -> Any:  # noqa: ANN401
    kind = {"Content-Type": "application/octet-stream"}
    return person.request("PUT", f"{path}/voice", content=content, headers=kind)


def let_time_pass(db: Session) -> None:
    db.execute(text("UPDATE capsules SET opens_on = current_date"))
    db.commit()


def test_nobody_reads_a_capsule_before_its_day(
    join: Join, browser: Browser, add_recipe: AddRecipe, db: Session
) -> None:
    add_recipe()
    ada = join()
    made = seal(ada, slug="chicken-tagine")
    path, link = f"{MINE}/{made.json()['capsule']['id']}", {"X-Link-Secret": made.json()["secret"]}
    assert send_voice(ada, path).status_code == 200

    mine, held = ada.get(MINE), browser.get(HELD, headers=link)

    assert WORDS not in made.text + mine.text + held.text
    assert "tagine" not in (made.text + mine.text + held.text).lower()
    assert (held.json()["to"], held.json()["has_voice"], held.json()["open"]) == (
        "Rose",
        True,
        False,
    )
    assert error_code(ada.get(f"{path}/voice")) == "too_early"
    assert error_code(browser.get(f"{HELD}/voice", headers=link)) == "too_early"

    let_time_pass(db)

    opened = browser.get(HELD, headers=link).json()
    assert (opened["words"], opened["recipe"]["slug"]) == (WORDS, "chicken-tagine")
    heard = browser.get(f"{HELD}/voice", headers=link)
    assert (heard.content, heard.headers["content-type"]) == (VOICE, "audio/ogg")
    assert ada.get(f"{path}/voice").content == VOICE


def test_the_voice_goes_in_once_while_the_wax_is_warm(join: Join, db: Session) -> None:
    ada = join()
    first, second = (f"{MINE}/{seal(ada).json()['capsule']['id']}" for _ in range(2))

    assert error_code(send_voice(ada, first, b"<html>")) == "not_a_voice"
    assert send_voice(ada, first).status_code == 200
    assert error_code(send_voice(ada, first)) == "capsule_sealed"
    db.execute(text("UPDATE capsules SET created_at = now() - interval '2 hours'"))
    db.commit()
    assert error_code(send_voice(ada, second)) == "capsule_sealed"


def test_a_person_deletes_a_capsule_before_its_day(join: Join, db: Session) -> None:
    ada = join()
    path = f"{MINE}/{seal(ada).json()['capsule']['id']}"
    send_voice(ada, path)

    assert ada.delete(path).status_code == 204

    assert ada.get(MINE).json()["items"] == []
    waiting = db.scalar(text("SELECT count(*) FROM outbox WHERE kind = 'capsule.delete_voice'"))
    assert waiting == 1


def test_a_new_link_stops_the_old_one(join: Join, browser: Browser) -> None:
    ada = join()
    made = seal(ada).json()

    renewed = ada.post(f"{MINE}/{made['capsule']['id']}/link").json()

    assert browser.get(HELD, headers={"X-Link-Secret": made["secret"]}).status_code == 404
    assert browser.get(HELD, headers={"X-Link-Secret": renewed["secret"]}).status_code == 200


def test_nobody_else_touches_a_capsule(join: Join) -> None:
    ada, eve = join("ada"), join("eve")
    path = f"{MINE}/{seal(ada).json()['capsule']['id']}"

    assert eve.get(f"{path}/voice").status_code == 404
    assert send_voice(eve, path).status_code == 404
    assert eve.post(f"{path}/link").status_code == 404
    assert eve.delete(path).status_code == 404
    assert eve.get(MINE).json()["items"] == []


@pytest.mark.parametrize(
    "changes",
    [
        {"opens_on": "2020-01-01"},
        {"opens_on": "2199-01-01"},
        {"words": ""},
        {"words": "Read https://evil.example"},
    ],
)
def test_a_capsule_that_makes_no_sense_is_refused(join: Join, changes: dict[str, Any]) -> None:
    assert seal(join(), **changes).status_code == 422


def test_the_author_learns_once_that_the_day_has_come(join: Join, db: Session) -> None:
    ada = join()
    seal(ada)
    announce(db)
    db.commit()
    assert kinds(ada) == []

    let_time_pass(db)
    for _ in range(2):
        announce(db)
        db.commit()

    assert kinds(ada) == ["capsule"]


def test_the_voice_leaves_with_the_account(join: Join, db: Session) -> None:
    ada = join()
    send_voice(ada, f"{MINE}/{seal(ada).json()['capsule']['id']}")
    user_id = db.scalar(text("SELECT user_id FROM capsules"))

    from app.sitewide.privacy.erasure import erase

    assert erase(db, user_id)

    waiting = db.scalar(text("SELECT count(*) FROM outbox WHERE kind = 'capsule.delete_voice'"))
    assert waiting == 1
