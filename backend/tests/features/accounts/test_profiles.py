"""F01: own profile, public profile, and invitations by an administrator."""

import pytest

from app.modules.accounts.models import Role
from tests.features.browser import Browser, error_code
from tests.features.people import Join


def test_a_member_edits_only_the_own_profile(join: Join) -> None:
    ada, bob = join("ada"), join("bob")

    response = ada.patch("/me", {"display_name": " Ada L. ", "biography": "Soups <b>first</b>"})

    assert response.status_code == 200
    assert response.json()["display_name"] == "Ada L."
    assert bob.get("/me").json()["display_name"] == "Bob"
    public = bob.get("/profiles/ADA").json()
    assert public == {
        "handle": "ada",
        "display_name": "Ada L.",
        "biography": "Soups <b>first</b>",
        "follower_count": 0,
        "recipe_count": 0,
    }


@pytest.mark.parametrize(
    "change", [{"role": "administrator"}, {"email": "x@example.com"}, {"handle": "root"}]
)
def test_role_address_and_handle_cannot_be_slipped_into_an_edit(
    join: Join, change: dict[str, str]
) -> None:
    ada = join("ada")
    before = ada.get("/me").json()

    assert ada.patch("/me", change).status_code == 422
    assert ada.get("/me").json() == before


def test_a_public_profile_never_shows_the_address(join: Join, browser: Browser) -> None:
    join("ada")

    response = browser.get("/profiles/ada")

    assert response.status_code == 200
    assert "example.com" not in response.text
    assert browser.get("/profiles/nobody").status_code == 404


def test_an_administrator_invites_a_member(join: Join, browser: Browser) -> None:
    admin = join("root1", Role.ADMINISTRATOR)

    created = admin.post("/admin/invitations")

    assert created.status_code == 201
    path, _, token = created.json()["link"].partition("#invitation=")
    assert path == "http://testserver/register"
    account = {
        "invitation": token,
        "email": "new@example.com",
        "password": "correct horse battery",
        "handle": "newcomer",
        "display_name": "New",
    }
    assert browser.post("/auth/register", account).status_code == 201
    listed = admin.get("/admin/invitations")
    assert [item["used_by"] for item in listed.json()["items"]] == ["newcomer", "root1"]
    assert token not in listed.text


def test_invitations_are_for_administrators_only(join: Join, browser: Browser) -> None:
    ada = join("ada")

    for response in (ada.post("/admin/invitations"), ada.get("/admin/invitations")):
        assert response.status_code == 403
        assert error_code(response) == "forbidden"
    assert browser.get("/admin/invitations").status_code == 401
