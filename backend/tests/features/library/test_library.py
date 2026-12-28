"""F07: favorites and collections."""

from concurrent.futures import ThreadPoolExecutor

from app.modules.accounts.models import Role
from tests.features.browser import Browser, error_code
from tests.features.catalog.recipes import AddRecipe
from tests.features.people import Join


def _titles(answer: dict[str, list[dict[str, str]]]) -> list[str]:
    return [item["title"] for item in answer["items"]]


def test_a_favorite_is_kept_once_and_can_be_removed(join: Join, add_recipe: AddRecipe) -> None:
    ada = join()
    slug = add_recipe().slug

    with ThreadPoolExecutor(4) as pool:
        answers = pool.map(lambda _: ada.put(f"/me/favorites/{slug}").status_code, range(4))
        assert set(answers) == {204}

    assert len(ada.get("/me/favorites").json()["items"]) == 1
    assert ada.get(f"/me/kept/{slug}").json()["favorite"] is True
    assert ada.delete(f"/me/favorites/{slug}").status_code == 204
    assert ada.delete(f"/me/favorites/{slug}").status_code == 204
    assert ada.get("/me/favorites").json()["items"] == []


def test_favorites_come_by_pages_the_last_added_first(join: Join, add_recipe: AddRecipe) -> None:
    ada = join()
    for number in range(26):
        ada.put(f"/me/favorites/{add_recipe(title=f'Dish {number:02}').slug}")

    first = ada.get("/me/favorites").json()
    second = ada.get(f"/me/favorites?cursor={first['next_cursor']}").json()

    assert _titles(first) + _titles(second) == [f"Dish {number:02}" for number in range(25, -1, -1)]
    assert second["next_cursor"] is None


def test_a_hidden_recipe_leaves_the_lists_and_comes_back(join: Join, add_recipe: AddRecipe) -> None:
    ada, chief = join("ada"), join("chief", Role.ADMINISTRATOR)
    slug = add_recipe().slug
    ada.put(f"/me/favorites/{slug}")
    collection = ada.post("/me/collections", {"name": "Winter"}).json()["id"]
    ada.put(f"/me/collections/{collection}/recipes/{slug}")
    address = f"/admin/recipes/{slug}/visibility"

    chief.post(address, {"visible": False, "note": "Rights"})

    assert ada.get("/me/favorites").json()["items"] == []
    assert ada.get("/me/collections").json()["items"][0]["recipe_count"] == 0
    assert ada.get(f"/me/collections/{collection}").json()["items"] == []
    assert ada.put(f"/me/favorites/{slug}").status_code == 404
    chief.post(address, {"visible": True, "note": "Settled"})
    assert len(ada.get("/me/favorites").json()["items"]) == 1


def test_a_collection_is_named_filled_renamed_and_deleted(
    join: Join, add_recipe: AddRecipe
) -> None:
    ada = join()
    slug = add_recipe().slug
    created = ada.post("/me/collections", {"name": " Winter "})
    address = f"/me/collections/{created.json()['id']}"

    for _ in range(2):
        assert ada.put(f"{address}/recipes/{slug}").status_code == 204

    assert (created.status_code, created.json()["name"]) == (201, "Winter")
    assert ada.get("/me/collections").json()["items"][0]["recipe_count"] == 1
    assert ada.patch(address, {"name": "Cold days"}).status_code == 204
    opened = ada.get(address).json()
    assert (opened["name"], len(opened["items"])) == ("Cold days", 1)
    (choice,) = ada.get(f"/me/kept/{slug}").json()["collections"]
    assert (choice["name"], choice["contains"]) == ("Cold days", True)
    ada.delete(f"{address}/recipes/{slug}")
    assert ada.get(address).json()["items"] == []
    assert ada.delete(address).status_code == 204
    assert ada.get(address).status_code == 404


def test_two_collections_cannot_have_the_same_name(join: Join) -> None:
    ada = join()
    ada.post("/me/collections", {"name": "Winter"})

    again = ada.post("/me/collections", {"name": "winter"})

    assert (again.status_code, error_code(again)) == (409, "name_taken")
    assert again.json()["error"]["fields"] == ["name"]
    assert ada.post("/me/collections", {"name": " "}).status_code == 422
    assert join("bob").post("/me/collections", {"name": "Winter"}).status_code == 201


def test_collections_are_private(join: Join, browser: Browser, add_recipe: AddRecipe) -> None:
    ada, bob = join("ada"), join("bob", Role.ADMINISTRATOR)
    slug = add_recipe().slug
    address = f"/me/collections/{ada.post('/me/collections', {'name': 'Mine'}).json()['id']}"

    assert browser.get("/me/favorites").status_code == 401
    assert browser.get(address).status_code == 401
    assert bob.get(address).status_code == 404
    assert bob.patch(address, {"name": "Yours"}).status_code == 404
    assert bob.delete(address).status_code == 404
    assert bob.put(f"{address}/recipes/{slug}").status_code == 404
    assert bob.get("/me/collections").json()["items"] == []
