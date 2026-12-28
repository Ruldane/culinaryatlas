"""F17: reports, decisions, the record and appeals."""

from typing import Any

import pytest

from app.modules.accounts.models import Role
from tests.features.browser import Browser, error_code
from tests.features.community.conftest import Published, accept_followers, kinds, send
from tests.features.people import PASSWORD, Join


def _report(person: Browser, target: str, name: str, reason: str = "harassment") -> Any:  # noqa: ANN401
    return person.post("/reports", {"target": target, "name": name, "reason": reason})


def _desk(chief: Browser) -> Any:  # noqa: ANN401
    return chief.get("/admin/moderation").json()


def _decide(chief: Browser, action: str, note: str = "Against the rules") -> Any:  # noqa: ANN401
    report = _desk(chief)["reports"][0]
    return chief.patch(f"/admin/reports/{report['id']}", {"action": action, "note": note})


@pytest.fixture
def comment(join: Join, published: Published) -> tuple[Browser, str, dict[str, Any]]:
    """Bob says something under a recipe of Ada: who he is, where, and what."""
    ada, bob = join("ada"), join("bob")
    slug = published(ada)
    answer = bob.post(f"/recipes/{slug}/comments", {"body": "You cook like a goat."})
    return bob, slug, answer.json()


def test_a_reported_comment_is_hidden_at_once_and_recorded(
    comment: tuple[Browser, str, dict[str, Any]], join: Join, browser: Browser, chief: Browser
) -> None:
    bob, slug, words = comment
    eve = join("eve")
    assert _report(eve, "comment", words["id"]).status_code == 204
    assert _report(eve, "comment", words["id"]).status_code == 204
    # The words at the time of the report stay, whatever the author does next.
    bob.patch(f"/comments/{words['id']}", {"body": "You cook well."})

    (report,) = _desk(chief)["reports"]
    assert (report["excerpt"], report["reason"]) == ("You cook like a goat.", "harassment")
    assert (report["person"]["handle"], report["reporter"]["handle"]) == ("bob", "eve")
    assert report["recipe_slug"] == slug
    assert _decide(chief, "hidden").status_code == 204

    assert browser.get(f"/recipes/{slug}/comments").json()["items"] == []
    assert bob.patch(f"/comments/{words['id']}", {"body": "Again"}).status_code == 404
    desk = _desk(chief)
    assert desk["reports"] == []
    (line,) = desk["actions"]
    assert (line["action"], line["moderator"]["handle"], line["in_force"]) == (
        "hidden",
        "chief",
        True,
    )
    assert kinds(bob) == ["moderation"]


def test_a_dismissed_report_changes_nothing_and_stays_unknown_to_the_author(
    comment: tuple[Browser, str, dict[str, Any]], join: Join, browser: Browser, chief: Browser
) -> None:
    bob, slug, words = comment
    for reporter in (join("eve"), join("joe")):
        _report(reporter, "comment", words["id"])

    _decide(chief, "dismissed", "Only a joke")

    assert len(browser.get(f"/recipes/{slug}/comments").json()["items"]) == 1
    assert _desk(chief)["reports"] == []
    assert kinds(bob) == []
    assert bob.get("/me/decisions").json()["items"] == []


def test_an_author_appeals_once_and_the_decision_is_undone(
    comment: tuple[Browser, str, dict[str, Any]], join: Join, browser: Browser, chief: Browser
) -> None:
    bob, slug, words = comment
    eve = join("eve")
    _report(eve, "comment", words["id"])
    _decide(chief, "hidden")
    (decision,) = bob.get("/me/decisions").json()["items"]
    assert (decision["note"], decision["may_appeal"]) == ("Against the rules", True)
    assert "moderator" not in decision
    address = f"/me/decisions/{decision['id']}/appeal"

    assert eve.post(address, {"body": "Me too"}).status_code == 404
    assert bob.post(address, {"body": "We are friends."}).status_code == 204
    assert error_code(bob.post(address, {"body": "Please"})) == "already_appealed"
    (appeal,) = _desk(chief)["appeals"]
    assert (appeal["body"], appeal["decision"]["id"]) == ("We are friends.", decision["id"])
    answer = {"accepted": True, "note": "Understood"}
    assert chief.patch(f"/admin/appeals/{decision['id']}", answer).status_code == 204

    assert len(browser.get(f"/recipes/{slug}/comments").json()["items"]) == 1
    assert _desk(chief)["appeals"] == []
    actions = [item["action"] for item in bob.get("/me/decisions").json()["items"]]
    assert actions == ["undone", "hidden"]
    assert chief.patch(f"/admin/appeals/{decision['id']}", answer).status_code == 404


def test_a_refused_appeal_lets_the_decision_stand(
    comment: tuple[Browser, str, dict[str, Any]], join: Join, browser: Browser, chief: Browser
) -> None:
    bob, slug, words = comment
    _report(join("eve"), "comment", words["id"])
    _decide(chief, "hidden")
    (decision,) = bob.get("/me/decisions").json()["items"]
    bob.post(f"/me/decisions/{decision['id']}/appeal", {"body": "No"})

    chief.patch(
        f"/admin/appeals/{decision['id']}", {"accepted": False, "note": "The rule is clear"}
    )

    assert browser.get(f"/recipes/{slug}/comments").json()["items"] == []
    latest = bob.get("/me/decisions").json()["items"][0]
    assert (latest["action"], latest["note"]) == ("upheld", "The rule is clear")


def test_an_administrator_reads_only_the_reported_message(join: Join, chief: Browser) -> None:
    ada, bob, eve = join("ada"), join("bob"), join("eve")
    accept_followers(ada)
    bob.put("/profiles/ada/follow")
    send(bob, "ada", "A private thing")
    insult = send(bob, "ada", "An insult").json()["id"]

    assert _report(eve, "message", insult).status_code == 404
    assert error_code(_report(bob, "message", insult)) == "own_words"
    assert _report(ada, "message", insult).status_code == 204
    assert "A private thing" not in chief.get("/admin/moderation").text
    _decide(chief, "hidden")

    page = ada.get("/conversations/bob").json()
    assert [message["body"] for message in page["messages"]] == [None, "A private thing"]


def test_a_suspended_person_is_out_at_once_and_can_come_back(
    comment: tuple[Browser, str, dict[str, Any]], join: Join, browser: Browser, chief: Browser
) -> None:
    bob, slug, _ = comment
    _report(join("eve"), "person", "bob")

    _decide(chief, "suspended")

    assert bob.get("/me").status_code == 401
    assert bob.sign_in("bob@example.com", PASSWORD).status_code == 401
    assert browser.get("/profiles/bob").status_code == 404
    assert browser.get(f"/recipes/{slug}/comments").json()["items"] == []
    line = _desk(chief)["actions"][0]
    undo = f"/admin/decisions/{line['id']}/undo"
    assert chief.post(undo, {"note": "A mistake"}).status_code == 204
    assert chief.post(undo, {"note": "Twice"}).status_code == 404
    assert bob.sign_in("bob@example.com", PASSWORD).status_code == 200
    assert len(browser.get(f"/recipes/{slug}/comments").json()["items"]) == 1


def test_a_reported_recipe_leaves_the_catalog(
    join: Join, browser: Browser, chief: Browser, published: Published
) -> None:
    ada = join("ada")
    slug = published(ada)
    _report(join("eve"), "recipe", slug, "unsafe")

    _decide(chief, "hidden", "Raw beans")

    assert browser.get(f"/recipes/{slug}").status_code == 404
    assert kinds(ada) == ["moderation", "approved"]
    assert [item["slug"] for item in chief.get("/admin/recipes/hidden").json()["items"]] == [slug]
    # Shown again from the page of the recipes, the decision is no longer in force.
    chief.post(f"/admin/recipes/{slug}/visibility", {"visible": True, "note": "Corrected"})
    actions = _desk(chief)["actions"]
    assert [(line["action"], line["in_force"]) for line in actions] == [
        ("undone", False),
        ("hidden", False),
    ]


def test_only_administrators_decide_and_nobody_suspends_them(
    join: Join, browser: Browser, chief: Browser
) -> None:
    ada = join("ada")
    join("other", Role.ADMINISTRATOR)
    _report(ada, "person", "other")
    report = _desk(chief)["reports"][0]
    address = f"/admin/reports/{report['id']}"

    assert ada.get("/admin/moderation").status_code == 403
    assert browser.get("/admin/moderation").status_code == 401
    assert ada.patch(address, {"action": "dismissed", "note": "Me"}).status_code == 403
    assert error_code(_decide(chief, "suspended")) == "administrator_protected"
    assert error_code(_decide(chief, "hidden")) == "nothing_to_hide"
    assert len(_desk(chief)["reports"]) == 1
    assert browser.post("/reports", {}).status_code == 401
    assert _report(ada, "comment", "not-an-id").status_code == 404
