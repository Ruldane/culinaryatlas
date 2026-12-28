"""F15: comments and reactions."""

from concurrent.futures import ThreadPoolExecutor

from tests.features.browser import Browser, error_code
from tests.features.community.conftest import Published
from tests.features.people import Join


def test_a_comment_is_written_changed_and_deleted_by_its_author_only(
    join: Join, browser: Browser, published: Published
) -> None:
    ada, bob = join("ada"), join("bob")
    slug = published(ada)
    address = f"/recipes/{slug}/comments"

    comment = bob.post(address, {"body": "  <b>Good</b> with cumin.  "}).json()

    assert (comment["body"], comment["mine"]) == ("<b>Good</b> with cumin.", True)
    (seen,) = browser.get(address).json()["items"]
    assert (seen["author"]["handle"], seen["mine"], seen["edited_at"]) == ("bob", False, None)
    own = f"/comments/{comment['id']}"
    assert ada.patch(own, {"body": "Bad."}).status_code == 404
    assert ada.delete(own).status_code == 404
    assert bob.patch(own, {"body": "Good with mint."}).json()["edited_at"]
    assert browser.get(address).json()["items"][0]["body"] == "Good with mint."
    assert bob.delete(own).status_code == 204
    assert browser.get(address).json()["items"] == []


def test_a_comment_needs_an_account_words_and_a_public_recipe(
    join: Join, browser: Browser, chief: Browser, published: Published
) -> None:
    ada = join("ada")
    slug = published(ada)
    address = f"/recipes/{slug}/comments"

    assert browser.post(address, {"body": "Hello"}).status_code == 401
    assert ada.post(address, {"body": "   "}).status_code == 422
    assert ada.post(address, {"body": "a" * 2001}).status_code == 422
    chief.post(f"/admin/recipes/{slug}/visibility", {"visible": False, "note": "Rights"})
    assert ada.post(address, {"body": "Hello"}).status_code == 404
    assert browser.get(address).status_code == 404


def test_comments_come_by_pages_the_latest_first(
    join: Join, browser: Browser, published: Published
) -> None:
    ada = join("ada")
    address = f"/recipes/{published(ada)}/comments"
    for number in range(20):
        assert ada.post(address, {"body": f"Note {number}"}).status_code == 201
    assert error_code(ada.post(address, {"body": "One more"})) == "rate_limited"
    bob = join("bob")
    bob.post(address, {"body": "Note 20"})

    first = browser.get(address).json()
    second = browser.get(f"{address}?cursor={first['next_cursor']}").json()

    bodies = [item["body"] for item in first["items"] + second["items"]]
    assert bodies == [f"Note {number}" for number in range(20, -1, -1)]
    assert second["next_cursor"] is None


def test_a_reaction_counts_once_for_each_person(
    join: Join, browser: Browser, published: Published
) -> None:
    ada, bob = join("ada"), join("bob")
    address = f"/recipes/{published(ada)}/reactions"

    with ThreadPoolExecutor(4) as pool:
        answers = pool.map(lambda _: bob.put(f"{address}/loved").status_code, range(4))
        assert set(answers) == {204}
    ada.put(f"{address}/loved")
    bob.put(f"{address}/cooked")

    assert browser.get(address).json() == {"loved": 2, "cooked": 1, "mine": []}
    assert bob.get(address).json()["mine"] == ["cooked", "loved"]
    bob.delete(f"{address}/loved")
    assert bob.get(address).json() == {"loved": 1, "cooked": 1, "mine": ["cooked"]}
    assert bob.put(f"{address}/hated").status_code == 422
    assert browser.put(f"{address}/loved").status_code == 401
