"""F05: approval by an administrator, and what readers see meanwhile."""

from collections.abc import Callable
from typing import Any

from app.modules.accounts.models import Role
from tests.features.browser import Browser, error_code
from tests.features.people import Join
from tests.features.studio.conftest import CONTENT, Write, approve, submit


def test_readers_see_a_recipe_only_after_approval(
    join: Join, browser: Browser, write: Write
) -> None:
    ada, chief = join("ada"), join("chief", Role.ADMINISTRATOR)
    draft = write(ada)

    assert submit(ada, draft).json()["status"] == "submitted"
    assert browser.get("/recipes").json()["total"] == 0
    (waiting,) = chief.get("/admin/reviews").json()["items"]
    assert (waiting["title"], waiting["author"]["handle"], waiting["first_time"]) == (
        "Lentils of the week",
        "ada",
        True,
    )
    assert approve(chief, draft).status_code == 204

    recipe = browser.get("/recipes/lentils-of-the-week").json()
    assert recipe["author"] == {"handle": "ada", "display_name": "Ada"}
    assert recipe["total_minutes"] == 40
    assert [line["quantity"] for line in recipe["ingredients"]] == ["1.5", "2", None]
    assert recipe["ingredients"][1]["quantity_max"] == "3"
    assert chief.get("/admin/reviews").json()["items"] == []
    own = ada.get(f"/studio/recipes/{draft['id']}").json()
    assert (own["status"], own["slug"]) == ("published", "lentils-of-the-week")


def test_changes_stay_hidden_until_they_are_approved(
    join: Join, browser: Browser, write: Write
) -> None:
    ada, chief = join("ada"), join("chief", Role.ADMINISTRATOR)
    draft = write(ada)
    submit(ada, draft)
    approve(chief, draft)
    address = f"/studio/recipes/{draft['id']}"

    ada.patch(address, {"revision": 2, "content": CONTENT | {"title": "Better lentils"}})
    submit(ada, draft)

    assert browser.get("/recipes/lentils-of-the-week").json()["title"] == "Lentils of the week"
    approve(chief, draft)
    # The address stays, because people may have kept it.
    assert browser.get("/recipes/lentils-of-the-week").json()["title"] == "Better lentils"


def test_an_administrator_returns_a_recipe_with_a_reason(
    join: Join, write: Write, scalar: Callable[..., Any]
) -> None:
    ada, chief = join("ada"), join("chief", Role.ADMINISTRATOR)
    draft = write(ada)
    submit(ada, draft)
    version = chief.get(f"/admin/reviews/{draft['id']}").json()["version_id"]
    address = f"/admin/reviews/{draft['id']}/return"

    assert chief.post(address, {"version_id": version, "note": " "}).status_code == 422
    assert chief.post(address, {"version_id": version, "note": "How hot?"}).status_code == 204

    returned = ada.get(f"/studio/recipes/{draft['id']}").json()
    assert (returned["status"], returned["note"]) == ("returned", "How hot?")
    assert submit(ada, draft).status_code == 200
    assert scalar("SELECT string_agg(decision, ',') FROM recipe_reviews") == "returned"


def test_a_waiting_recipe_cannot_change_under_the_eyes_of_the_administrator(
    join: Join, write: Write
) -> None:
    ada, chief = join("ada"), join("chief", Role.ADMINISTRATOR)
    draft = write(ada)
    submit(ada, draft)
    read = chief.get(f"/admin/reviews/{draft['id']}").json()["version_id"]
    address = f"/studio/recipes/{draft['id']}"

    blocked = ada.patch(address, {"revision": 2, "content": CONTENT})
    twice = submit(ada, draft)
    assert (error_code(blocked), error_code(twice)) == ("draft_submitted", "draft_submitted")
    assert ada.post(f"{address}/withdraw").json()["status"] == "editing"
    assert error_code(ada.post(f"{address}/withdraw")) == "draft_not_submitted"
    submit(ada, draft)

    late = chief.post(f"/admin/reviews/{draft['id']}/approve", {"version_id": read})

    assert (late.status_code, error_code(late)) == (409, "review_changed")


def test_an_administrator_hides_a_published_recipe_and_shows_it_again(
    join: Join, browser: Browser, write: Write, scalar: Callable[..., Any]
) -> None:
    ada, chief = join("ada"), join("chief", Role.ADMINISTRATOR)
    draft = write(ada)
    submit(ada, draft)
    approve(chief, draft)
    address = "/admin/recipes/lentils-of-the-week/visibility"

    assert chief.post(address, {"visible": False, "note": "Complaint"}).status_code == 204

    assert browser.get("/recipes/lentils-of-the-week").status_code == 404
    assert ada.get("/studio/recipes").json()["items"][0]["withdrawn"] is True
    (hidden,) = chief.get("/admin/recipes/hidden").json()["items"]
    assert (hidden["slug"], hidden["title"]) == ("lentils-of-the-week", "Lentils of the week")
    assert chief.post(address, {"visible": True, "note": "Settled"}).status_code == 204
    assert chief.get("/admin/recipes/hidden").json()["items"] == []
    assert browser.get("/recipes/lentils-of-the-week").status_code == 200
    decisions = scalar("SELECT string_agg(decision, ',' ORDER BY id) FROM recipe_reviews")
    assert decisions == "approved,retracted,restored"


def test_members_cannot_review(join: Join, browser: Browser, write: Write) -> None:
    ada = join()
    draft = write(ada)
    submit(ada, draft)

    assert ada.get("/admin/reviews").status_code == 403
    assert ada.get(f"/admin/reviews/{draft['id']}").status_code == 403
    assert browser.get("/admin/reviews").status_code == 401
    body = {"visible": False, "note": "x"}
    assert ada.post("/admin/recipes/anything/visibility", body).status_code == 403


def test_two_recipes_with_the_same_title_have_different_addresses(
    join: Join, browser: Browser, write: Write
) -> None:
    ada, chief = join("ada"), join("chief", Role.ADMINISTRATOR)
    for _ in range(2):
        draft = write(ada)
        submit(ada, draft)
        approve(chief, draft)

    slugs = {item["slug"] for item in browser.get("/recipes").json()["items"]}
    assert len(slugs) == 2
    assert "lentils-of-the-week" in slugs


def test_the_queue_is_read_by_country_and_approved_together(
    join: Join, browser: Browser, write: Write
) -> None:
    ada, chief = join("ada"), join("chief", Role.ADMINISTRATOR)
    drafts = [
        write(ada, title="Couscous", countries=["MA"]),
        write(ada, title="Harira", countries=["MA", "FR"]),
        write(ada, title="Lentils"),
    ]
    for draft in drafts:
        submit(ada, draft)

    queue = chief.get("/admin/reviews", params={"country": "MA"}).json()

    assert [item["title"] for item in queue["items"]] == ["Couscous", "Harira"]
    assert queue["total"] == 3
    assert [(one["code"], one["count"]) for one in queue["countries"]] == [("FR", 2), ("MA", 2)]
    assert queue["items"][1]["card"]["countries"][0]["code"] == "MA"

    # The cook takes one back after the administrator has seen it.
    ada.post(f"/studio/recipes/{drafts[1]['id']}/withdraw")
    seen = [{"id": item["id"], "version_id": item["version_id"]} for item in queue["items"]]
    answer = chief.post("/admin/reviews/approve", {"recipes": seen})

    assert answer.json() == {"approved": 1, "left": [drafts[1]["id"]]}
    assert [one["title"] for one in browser.get("/recipes").json()["items"]] == ["Couscous"]
    assert ada.post("/admin/reviews/approve", {"recipes": seen}).status_code == 403
