"""F13 and F14: follow a cook, keep someone away, and the feed."""

from concurrent.futures import ThreadPoolExecutor

from tests.features.browser import Browser, error_code
from tests.features.community.conftest import Published
from tests.features.people import Join


def _feed(person: Browser) -> list[str]:
    return [item["recipe"]["title"] for item in person.get("/me/feed").json()["items"]]


def test_a_person_follows_a_cook_once_and_stops(join: Join, browser: Browser) -> None:
    ada, bob = join("ada"), join("bob")

    with ThreadPoolExecutor(4) as pool:
        answers = pool.map(lambda _: bob.put("/profiles/ada/follow").status_code, range(4))
        assert set(answers) == {204}

    assert browser.get("/profiles/ada").json()["follower_count"] == 1
    assert bob.get("/profiles/ada/relation").json()["following"] is True
    assert [cook["handle"] for cook in bob.get("/me/following").json()["items"]] == ["ada"]
    assert ada.get("/profiles/bob/relation").json()["following"] is False
    assert bob.delete("/profiles/ada/follow").status_code == 204
    assert bob.delete("/profiles/ada/follow").status_code == 204
    assert browser.get("/profiles/ada").json()["follower_count"] == 0


def test_nobody_follows_or_blocks_themselves_or_a_stranger(join: Join, browser: Browser) -> None:
    ada = join("ada")

    assert error_code(ada.put("/profiles/ada/follow")) == "same_person"
    assert error_code(ada.put("/me/blocks/ada")) == "same_person"
    assert ada.put("/profiles/nobody/follow").status_code == 404
    assert browser.put("/profiles/ada/follow").status_code == 401
    assert ada.get("/profiles/ada/relation").json()["myself"] is True


def test_the_page_of_a_cook_lists_only_public_recipes(
    join: Join, browser: Browser, chief: Browser, published: Published
) -> None:
    ada = join("ada")
    first, _ = published(ada, "Lentils"), published(ada, "Leek soup")
    published(join("bob"), "Bread")

    assert browser.get("/profiles/ada").json()["recipe_count"] == 2
    chief.post(f"/admin/recipes/{first}/visibility", {"visible": False, "note": "Rights"})

    assert browser.get("/profiles/ada").json()["recipe_count"] == 1
    items = browser.get("/recipes?cook=ada").json()["items"]
    assert [item["title"] for item in items] == ["Leek soup"]


def test_the_feed_holds_the_public_recipes_of_followed_cooks(
    join: Join, chief: Browser, published: Published
) -> None:
    ada, bob, eve = join("ada"), join("bob"), join("eve")
    first = published(ada, "Lentils")
    published(eve, "Bread")
    published(ada, "Leek soup")
    assert _feed(bob) == []

    bob.put("/profiles/ada/follow")
    assert _feed(bob) == ["Leek soup", "Lentils"]
    assert bob.get("/me/feed").json()["items"][0]["author"]["handle"] == "ada"

    chief.post(f"/admin/recipes/{first}/visibility", {"visible": False, "note": "Rights"})
    assert _feed(bob) == ["Leek soup"]
    bob.delete("/profiles/ada/follow")
    assert _feed(bob) == []


def test_the_pages_of_the_feed_do_not_shift(join: Join, published: Published) -> None:
    ada, bob = join("ada"), join("bob")
    bob.put("/profiles/ada/follow")
    for number in range(13):
        published(ada, f"Dish {number:02}")

    first = bob.get("/me/feed").json()
    published(ada, "Newer")
    second = bob.get(f"/me/feed?cursor={first['next_cursor']}").json()

    assert [item["recipe"]["title"] for item in second["items"]] == ["Dish 00"]
    assert second["next_cursor"] is None


def test_a_block_separates_two_people_without_saying_so(join: Join, published: Published) -> None:
    ada, bob = join("ada"), join("bob")
    slug = published(ada)
    bob.put("/profiles/ada/follow")
    ada.put("/profiles/bob/follow")
    bob.post(f"/recipes/{slug}/comments", {"body": "Mine was better."})

    assert ada.put("/me/blocks/bob").status_code == 204

    assert [person["handle"] for person in ada.get("/me/blocks").json()["items"]] == ["bob"]
    relation = bob.get("/profiles/ada/relation").json()
    assert (relation["following"], relation["blocked"]) == (False, False)
    assert ada.get("/profiles/bob/relation").json()["following"] is False
    for refused in (
        bob.put("/profiles/ada/follow"),
        ada.put("/profiles/bob/follow"),
        bob.post(f"/recipes/{slug}/comments", {"body": "Again."}),
        bob.put(f"/recipes/{slug}/reactions/loved"),
    ):
        assert (refused.status_code, error_code(refused)) == (403, "not_possible")
    assert ada.get(f"/recipes/{slug}/comments").json()["items"] == []

    ada.delete("/me/blocks/bob")
    assert bob.put("/profiles/ada/follow").status_code == 204
    assert len(ada.get(f"/recipes/{slug}/comments").json()["items"]) == 1
