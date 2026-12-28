"""F05: write a recipe."""

from collections.abc import Callable
from typing import Any

import pytest

from app.modules.accounts.models import Role
from tests.features.browser import Browser, error_code
from tests.features.catalog.recipes import AddRecipe
from tests.features.mailbox import Mailbox
from tests.features.people import Join
from tests.features.pictures import picture
from tests.features.studio.conftest import CONTENT, Write, submit


def test_a_draft_can_be_incomplete_and_is_found_again(join: Join) -> None:
    ada = join()
    started = ada.post("/studio/recipes", {})
    address = f"/studio/recipes/{started.json()['id']}"

    saved = ada.patch(address, {"revision": 1, "content": {"title": " Lentils "}})

    assert started.status_code == 201
    assert saved.json()["revision"] == 2
    again = ada.get(address).json()
    assert (again["content"]["title"], again["status"], again["slug"]) == (
        "Lentils",
        "editing",
        None,
    )
    (item,) = ada.get("/studio/recipes").json()["items"]
    assert item["title"] == "Lentils"


def test_two_open_pages_cannot_overwrite_each_other(join: Join, write: Write) -> None:
    ada = join()
    draft = write(ada)
    address = f"/studio/recipes/{draft['id']}"
    ada.patch(address, {"revision": draft["revision"], "content": {"title": "First"}})

    late = ada.patch(address, {"revision": draft["revision"], "content": {"title": "Second"}})

    assert (late.status_code, error_code(late)) == (409, "draft_changed")
    assert ada.get(address).json()["content"]["title"] == "First"


def test_a_draft_is_private(join: Join, browser: Browser, write: Write) -> None:
    draft = write(join("ada"))
    address = f"/studio/recipes/{draft['id']}"
    change = {"revision": 2, "content": CONTENT}

    assert browser.get(address).status_code == 401
    for other in (join("bob"), join("chief", Role.ADMINISTRATOR)):
        assert other.get(address).status_code == 404
        assert other.patch(address, change).status_code == 404
        assert other.delete(address).status_code == 404
        assert submit(other, draft).status_code == 404


def test_the_preview_shows_the_page_even_when_words_are_missing(join: Join, write: Write) -> None:
    ada = join()
    draft = write(ada, ingredients=[{"quantity": "a few", "name": "olives"}], steps=[], title="")

    preview = ada.get(f"/studio/recipes/{draft['id']}/preview").json()

    assert preview["total_minutes"] == 40
    assert preview["countries"] == [{"code": "FR", "name": "France"}]
    assert preview["author"] == {"handle": "ada", "display_name": "Ada"}
    assert preview["ingredients"][0]["text"] == "a few olives"
    assert preview["steps"] == []


@pytest.mark.parametrize(
    ("changes", "fields"),
    [
        ({"title": "", "description": ""}, ["title", "description"]),
        ({"ingredients": [], "steps": []}, ["ingredients", "steps"]),
        (
            {"ingredients": [{"quantity": "a few", "name": "olives"}, {"quantity": "1"}]},
            ["ingredients.0.quantity", "ingredients.1.name"],
        ),
        ({"ingredients": [{"unit": "cup", "name": "rice"}]}, ["ingredients.0.quantity"]),
        ({"steps": [{"instruction": ""}]}, ["steps.0.instruction"]),
        ({"total_minutes": 5}, ["total_minutes"]),
    ],
)
def test_an_incomplete_recipe_names_what_is_missing(
    join: Join, write: Write, changes: dict[str, Any], fields: list[str]
) -> None:
    ada = join()

    response = submit(ada, write(ada, **changes))

    assert (response.status_code, error_code(response)) == (422, "draft_incomplete")
    assert response.json()["error"]["fields"] == fields


def test_the_cook_must_confirm_the_rights(join: Join, write: Write) -> None:
    ada = join()
    draft = write(ada)

    response = ada.post(f"/studio/recipes/{draft['id']}/submit", {"rights_confirmed": False})

    assert response.status_code == 422
    assert ada.get(f"/studio/recipes/{draft['id']}").json()["status"] == "editing"


def test_a_licensed_photo_needs_its_credits_and_a_description(
    join: Join, write: Write, mailbox: Mailbox
) -> None:
    ada = join()
    media_id = ada.request("POST", "/media", content=picture()).json()["id"]
    early = submit(ada, write(ada, photo={"media_id": media_id, "alt_text": "Lentils"}))
    assert (early.status_code, error_code(early)) == (409, "photo_not_ready")
    mailbox.deliver()

    response = submit(ada, write(ada, photo={"media_id": media_id, "rights": "licensed"}))

    assert response.json()["error"]["fields"] == [
        "photo.attribution",
        "photo.license",
        "photo.license_url",
        "photo.alt_text",
    ]


def test_the_photo_of_another_cook_is_refused(join: Join, write: Write) -> None:
    media_id = join("bob").request("POST", "/media", content=picture()).json()["id"]
    ada = join("ada")
    draft = write(ada)

    response = ada.patch(
        f"/studio/recipes/{draft['id']}",
        {"revision": 2, "content": CONTENT | {"photo": {"media_id": media_id}}},
    )

    assert response.status_code == 404


def test_deleting_a_recipe_removes_its_photo(
    join: Join, write: Write, mailbox: Mailbox, scalar: Callable[..., Any]
) -> None:
    ada = join()
    media_id = ada.request("POST", "/media", content=picture()).json()["id"]
    mailbox.deliver()
    draft = write(ada, photo={"media_id": media_id, "alt_text": "Lentils"})
    assert submit(ada, draft).status_code == 200

    assert ada.delete(f"/studio/recipes/{draft['id']}").status_code == 204

    assert ada.get("/studio/recipes").json()["items"] == []
    assert ada.get(f"/media/{media_id}").status_code == 404
    assert scalar("SELECT count(*) FROM recipe_versions") == 0


def test_only_administrators_edit_a_recipe_without_a_cook(
    join: Join, add_recipe: AddRecipe
) -> None:
    recipe = add_recipe()
    chief = join("chief", Role.ADMINISTRATOR)

    draft = chief.post("/studio/recipes", {"slug": recipe.slug})
    again = chief.post("/studio/recipes", {"slug": recipe.slug})

    assert join("bob").post("/studio/recipes", {"slug": recipe.slug}).status_code == 404
    assert draft.json()["status"] == "published"
    assert again.json()["id"] == draft.json()["id"]
    lines = draft.json()["content"]["ingredients"]
    assert [(line["quantity"], line["unit"]) for line in lines] == [
        ("1.2", "kg"),
        ("0.5", None),
        ("", None),
    ]
