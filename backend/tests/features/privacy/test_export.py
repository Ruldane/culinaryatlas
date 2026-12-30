"""A person receives what the site knows, and nothing about anyone else."""

from uuid import uuid4

from sqlalchemy import Table
from sqlalchemy.sql import visitors

from app.infrastructure.orm import Base
from app.sitewide.privacy.export import export_queries
from tests.features.browser import Browser, error_code
from tests.features.community.conftest import Published, accept_followers, send
from tests.features.people import PASSWORD, Join
from tests.features.privacy.conftest import hide_advert

# Tables that name a person, and why the export leaves them out.
LEFT_OUT = {
    "conversation_reads": "only says up to where a conversation was read",
    "email_tokens": "a link that waits in the inbox",
    "import_items": "work of an administrator for the site",
    "invitations": "work of an administrator for the site",
    "recipe_reviews": "work of an administrator for the site",
    "second_factors": "a secret",
}


def test_every_table_about_a_person_is_exported_or_explained() -> None:
    about_people = {
        table.name
        for table in Base.metadata.tables.values()
        if any(key.column.table.name == "users" for key in table.foreign_keys)
    }
    read = {
        part.name
        for query in export_queries(uuid4()).values()
        for part in visitors.iterate(query)
        if isinstance(part, Table)
    }

    assert about_people - read == set(LEFT_OUT)


def test_the_export_holds_the_words_of_the_person(join: Join, published: Published) -> None:
    ada, bob = join("ada"), join("bob")
    slug = published(ada, "Lentils of the week")
    bob.put("/profiles/ada/follow")
    accept_followers(ada)
    send(bob, "ada", "Is it better the next day?")
    bob.post(f"/recipes/{slug}/comments", {"body": "Cooked twice already."})
    ada.post("/me/pantry/items", {"items": [{"name": "rice", "quantity": "1", "unit": "kg"}]})

    answer = ada.get("/me/export")

    assert answer.status_code == 200, answer.text
    assert answer.headers["cache-control"] == "no-store"
    assert "attachment" in answer.headers["content-disposition"]
    data = answer.json()
    assert data["account"][0]["email"] == "ada@example.com"
    assert data["recipes"][0]["slug"] == slug
    assert data["recipe_drafts"][0]["content"]["title"] == "Lentils of the week"
    assert data["pantry"][0]["name"] == "rice"
    assert data["messages"][0]["from"] == "bob"
    # The comment belongs to its author.
    assert data["comments"] == []
    assert bob.get("/me/export").json()["comments"][0]["body"] == "Cooked twice already."


def test_the_export_never_holds_a_secret_or_the_address_of_someone_else(
    join: Join, chief: Browser, published: Published
) -> None:
    ada, bob = join("ada"), join("bob")
    slug = published(ada)
    bob.put("/profiles/ada/follow")
    hide_advert(bob, slug, reporter=ada, chief=chief)

    text = bob.get("/me/export").text

    assert "Advertising." in text
    for secret in ("hash", "ada@example.com", "chief", "argon2"):
        assert secret not in text


def test_only_the_person_can_ask_and_not_all_day(join: Join, browser: Browser) -> None:
    assert error_code(browser.get("/me/export")) == "unauthorized"
    ada = join("ada")
    answers = [ada.get("/me/export").status_code for _ in range(6)]

    assert answers == [200] * 5 + [429]


def test_the_password_is_asked_before_a_deletion(join: Join) -> None:
    ada = join("ada")

    assert error_code(ada.post("/me/delete", {"password": "wrong"})) == "password_wrong"
    assert ada.get("/me").status_code == 200
    assert ada.post("/me/delete", {"password": PASSWORD}).status_code == 204
