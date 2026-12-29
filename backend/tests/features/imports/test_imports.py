"""F08: import recipes from the approved source."""

from typing import Any

import pytest
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.modules.accounts.models import Role
from app.modules.imports import work
from tests.features.browser import Browser, error_code
from tests.features.imports.fake_library import SOUP
from tests.features.mailbox import Mailbox
from tests.features.people import Join

PAGE = "Cookbook:Lentil Soup"


@pytest.fixture
def chief(join: Join) -> Browser:
    return join("chief", Role.ADMINISTRATOR)


def ask(chief: Browser, *pages: str, country: str = "TR") -> Any:  # noqa: ANN401
    return chief.post("/admin/imports", {"pages": pages or [PAGE], "country": country})


def first(chief: Browser) -> dict[str, Any]:
    item: dict[str, Any] = chief.get("/admin/imports").json()["items"][0]
    return item


def test_an_import_waits_for_approval_with_its_credits(
    chief: Browser, browser: Browser, mailbox: Mailbox
) -> None:
    mailbox.library.pages[PAGE] = SOUP
    assert (ask(chief).status_code, first(chief)["status"]) == (202, "waiting")

    mailbox.deliver()

    item = first(chief)
    assert (item["status"], item["in_review"]) == ("staged", True)
    assert browser.get("/recipes").json()["items"] == []
    review = chief.get(f"/admin/reviews/{item['recipe_id']}").json()
    recipe = review["recipe"]
    assert (review["origin"], review["author"], recipe["title"]) == (
        "imported",
        None,
        "Lentil Soup",
    )
    assert recipe["description"] == "Lentil soup is a soup for cold days."
    assert (recipe["prep_minutes"], recipe["cook_minutes"], recipe["servings"]) == (10, 60, 4)
    assert recipe["course"] == "soup"
    assert recipe["source"]["license"] == "CC BY-SA 4.0"
    assert recipe["source"]["revision"] == "123"
    assert recipe["photo"]["attribution"] == "Ana & Co"
    assert [(line["name"], line["note"]) for line in recipe["ingredients"]] == [
        ("red lentils", "rinsed"),
        ("garlic", None),
        ("Salt", "to taste"),
    ]
    assert recipe["steps"][1]["instruction"] == "Simmer for 45 minutes. Stir often."

    body = {"version_id": review["version_id"]}
    assert chief.post(f"/admin/reviews/{item['recipe_id']}/approve", body).status_code == 204
    assert len(browser.get("/recipes").json()["items"]) == 1
    assert browser.get(f"/media/{recipe['photo']['media_id']}/small").status_code == 200


def test_the_same_page_or_the_same_words_are_imported_once(
    chief: Browser, mailbox: Mailbox
) -> None:
    mailbox.library.pages |= {PAGE: SOUP, "Cookbook:Red Soup": SOUP}
    ask(chief)
    mailbox.deliver()

    ask(chief, "https://en.wikibooks.org/wiki/Cookbook:Lentil_Soup", "Cookbook:red Soup")
    mailbox.deliver()

    items = chief.get("/admin/imports").json()["items"]
    assert {item["page"]: item["reason"] for item in items} == {
        PAGE: None,
        "Cookbook:Red Soup": "duplicate",
    }
    assert len(chief.get("/admin/reviews").json()["items"]) == 1


@pytest.mark.parametrize(
    ("markup", "reason"),
    [
        (None, "not_found"),
        (SOUP.replace("== Procedure ==", "== History =="), "no_method"),
        (SOUP.replace("== Ingredients ==", "== Food =="), "no_ingredients"),
        (SOUP.replace("'''Lentil soup''' is a [[Cookbook:Soup|soup]] for", ""), "no_description"),
        (SOUP.replace("* 1 ½", "{| class=wikitable\n* 1 ½"), "table"),
        (SOUP.replace("red lentils", "{{unknown|3}} lentils"), "template"),
        (SOUP.replace("=== Base ===", "For twice as many, see below"), "free_text"),
        (SOUP.replace("Rinse", "Rinse " * 500), "too_long"),
    ],
)
def test_a_page_that_is_not_understood_is_set_aside(
    chief: Browser, mailbox: Mailbox, markup: str | None, reason: str
) -> None:
    if markup:
        mailbox.library.pages[PAGE] = (
            markup.replace("cold days.<ref>A book</ref>", "")
            if (reason == "no_description")
            else markup
        )
    ask(chief)
    mailbox.deliver()

    assert (first(chief)["status"], first(chief)["reason"]) == ("refused", reason)
    assert chief.get("/admin/reviews").json()["items"] == []


def test_a_refused_page_can_be_tried_again(chief: Browser, mailbox: Mailbox) -> None:
    ask(chief)
    mailbox.deliver()
    mailbox.library.pages[PAGE] = SOUP

    ask(chief)
    mailbox.deliver()

    assert (first(chief)["status"], first(chief)["reason"]) == ("staged", None)


def test_a_text_without_the_approved_license_is_refused(chief: Browser, mailbox: Mailbox) -> None:
    mailbox.library.pages[PAGE] = SOUP
    mailbox.library.license_url = "https://example.org/all-rights-reserved"
    ask(chief)
    mailbox.deliver()

    assert first(chief)["reason"] == "license"


@pytest.mark.parametrize("problem", ["license", "file"])
def test_a_photo_that_cannot_be_used_is_left_out(
    chief: Browser, mailbox: Mailbox, problem: str
) -> None:
    mailbox.library.pages[PAGE] = SOUP
    if problem == "license":
        mailbox.library.photo_license_url = "https://creativecommons.org/licenses/by-nc/2.0"
    else:
        mailbox.library.photo = b"<html>"
    ask(chief)
    mailbox.deliver()

    review = chief.get(f"/admin/reviews/{first(chief)['recipe_id']}").json()
    assert review["recipe"]["photo"] is None


def test_the_work_starts_again_after_a_failure(chief: Browser, mailbox: Mailbox) -> None:
    mailbox.library.pages[PAGE] = SOUP
    mailbox.library.broken = True
    ask(chief)
    mailbox.deliver()
    assert first(chief)["status"] == "waiting"

    mailbox.library.broken = False
    ask(chief)
    mailbox.deliver()

    assert first(chief)["status"] == "staged"


def test_many_pages_are_read_in_several_runs(chief: Browser, mailbox: Mailbox) -> None:
    ask(chief, *(f"Cookbook:Page {number}" for number in range(20)))
    mailbox.deliver()

    assert len(mailbox.library.asked) == 20
    assert all(item["status"] == "refused" for item in chief.get("/admin/imports").json()["items"])


def test_a_deleted_recipe_never_comes_back(
    chief: Browser, mailbox: Mailbox, browser: Browser
) -> None:
    mailbox.library.pages[PAGE] = SOUP
    ask(chief)
    mailbox.deliver()
    item = first(chief)
    review = chief.get(f"/admin/reviews/{item['recipe_id']}").json()
    chief.post(f"/admin/reviews/{item['recipe_id']}/approve", {"version_id": review["version_id"]})
    photo = f"/media/{review['recipe']['photo']['media_id']}/small"
    assert browser.get(photo).status_code == 200

    assert chief.delete(f"/studio/recipes/{item['recipe_id']}").status_code == 204
    mailbox.deliver()
    ask(chief)
    mailbox.deliver()

    assert browser.get(photo).status_code == 404
    assert first(chief)["status"] == "removed"
    assert browser.get("/recipes").json()["items"] == []


@pytest.mark.parametrize(
    "page",
    [
        "https://example.org/wiki/Cookbook:Soup",
        "https://en.wikibooks.org.example.org/wiki/Cookbook:Soup",
        "http://127.0.0.1/wiki/Cookbook:Soup",
        "https://en.wikibooks.org/wiki/Chess",
        "Chess",
        "Cookbook:",
        "Cookbook:A|Cookbook:B",
    ],
)
def test_another_source_is_refused(chief: Browser, page: str, mailbox: Mailbox) -> None:
    refused = ask(chief, page)

    assert (refused.status_code, error_code(refused)) == (422, "source_not_allowed")
    mailbox.deliver()
    assert mailbox.library.asked == []


def test_only_administrators_import(join: Join, browser: Browser) -> None:
    assert ask(browser).status_code == 401
    assert ask(join("ada")).status_code == 403
    assert join("bob").get("/admin/imports").status_code == 403


def test_a_second_worker_leaves_the_pages_to_the_first(
    chief: Browser, mailbox: Mailbox, db: Session
) -> None:
    mailbox.library.pages[PAGE] = SOUP
    ask(chief)

    db.execute(text("SELECT pg_advisory_xact_lock(:key)"), {"key": work.LOCK})
    mailbox.deliver()

    assert first(chief)["status"] == "waiting"
    db.rollback()
    ask(chief)
    mailbox.deliver()
    assert first(chief)["status"] == "staged"


def test_a_long_list_is_read_in_several_short_runs(
    chief: Browser, mailbox: Mailbox, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(work, "LONGEST_RUN_SECONDS", 0)
    pages = [f"Cookbook:Soup {number}" for number in range(3)]
    for number, page in enumerate(pages):
        mailbox.library.pages[page] = SOUP.replace("red lentils", f"red lentils {number}")
    ask(chief, *pages)

    mailbox.deliver()

    items = chief.get("/admin/imports").json()["items"]
    assert [item["status"] for item in items] == ["staged"] * 3
