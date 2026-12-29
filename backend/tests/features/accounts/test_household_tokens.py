"""F26: what a program reads and adds in the household of a person, and what it never sees."""

from uuid import uuid4

from tests.features.accounts.test_api_tokens import FILL, HOUSEHOLD, READ, RUN, call, create
from tests.features.browser import Browser, error_code
from tests.features.catalog.recipes import AddRecipe
from tests.features.people import Join

LEEKS = {"items": [{"name": "leeks", "quantity": "2"}]}
DAY = "2026-12-29"


def test_a_program_adds_and_reads_the_household(
    join: Join, browser: Browser, add_recipe: AddRecipe
) -> None:
    add_recipe(title="Lentil soup")
    ada, slug = join(), "lentil-soup"
    token = create(ada, HOUSEHOLD, FILL)
    basket = {"name": "Friday", "recipes": [{"slug": slug}]}
    for path, body in (
        ("/me/pantry/items", LEEKS),
        ("/me/meal-plan/entries", {"slug": slug, "day": DAY, "slot": "dinner"}),
        ("/me/shopping-lists/from-basket", basket),
        ("/me/journal", {"slug": slug, "cooked_on": "2026-01-02"}),
    ):
        assert call(browser, token, path, body).status_code == 201, path
    headers = {"Authorization": f"Bearer {token}"}
    kept = browser.client.put(f"/api/v1/me/favorites/{slug}", headers=headers)
    assert kept.status_code == 204

    (shopping,) = call(browser, token, "/me/shopping-lists").json()["items"]
    for path in (
        "/me/pantry/items",
        f"/me/meal-plan?start={DAY}&end={DAY}",
        f"/me/shopping-lists/{shopping['id']}",
        "/me/journal",
        "/me/favorites",
    ):
        assert len(call(browser, token, path).json()["items"]) >= 1, path
    for path in ("/me/passport", f"/me/ideas/waste?start={DAY}", "/me/ideas/next-buys"):
        assert call(browser, token, path).status_code == 200, path
    assert call(browser, token, "/me/suggestions").status_code == 200
    # The same things, seen by the person on the site.
    assert ada.get("/me/pantry/items").json()["items"][0]["name"] == "leeks"


def test_a_program_never_deletes_or_changes_what_is_there(join: Join, browser: Browser) -> None:
    ada = join()
    token = create(ada, HOUSEHOLD, FILL)
    (item,) = call(browser, token, "/me/pantry/items", LEEKS).json()["items"]
    headers = {"Authorization": f"Bearer {token}"}
    path = f"/api/v1/me/pantry/items/{item['id']}"

    assert browser.client.delete(path, headers=headers).status_code in (401, 403)
    changed = browser.client.patch(path, headers=headers, json={"name": "x"})
    assert changed.status_code in (401, 403)
    assert ada.get("/me/pantry/items").json()["items"][0]["name"] == "leeks"


def test_a_program_ticks_a_line_and_takes_none_out(join: Join, browser: Browser) -> None:
    ada, eve = join("ada"), join("eve")
    kept = ada.post("/me/shopping-lists", {"name": "Friday"}).json()
    line = ada.post(f"/me/shopping-lists/{kept['id']}/items", {"name": "leeks"}).json()
    path = f"/api/v1/me/shopping-lists/{kept['id']}/items/{line['id']}"

    def send(token: str, method: str) -> int:
        headers = {"Authorization": f"Bearer {token}"}
        body = {"bought": True} if method == "PATCH" else None
        return browser.client.request(method, path, headers=headers, json=body).status_code

    assert send(create(ada, HOUSEHOLD), "PATCH") == 403
    assert send(create(eve, FILL), "PATCH") == 404
    filling = create(ada, FILL)
    assert send(filling, "PATCH") == 200
    assert send(filling, "DELETE") in (401, 403)
    (seen,) = ada.get(f"/me/shopping-lists/{kept['id']}").json()["items"]
    assert (seen["name"], seen["bought"]) == ("leeks", True)


def test_a_list_of_someone_else_is_not_found(
    join: Join, browser: Browser, add_recipe: AddRecipe
) -> None:
    add_recipe(title="Lentil soup")
    ada, eve = join("ada"), join("eve")
    made = ada.post("/me/shopping-lists", {"name": "Private"}).json()
    token = create(eve, HOUSEHOLD, FILL)

    assert call(browser, token, f"/me/shopping-lists/{made['id']}").status_code == 404


def test_a_basket_shows_no_pantry_to_a_program(
    join: Join, browser: Browser, add_recipe: AddRecipe
) -> None:
    add_recipe(title="Lentil soup")
    ada = join()
    recipe = ada.get("/recipes/lentil-soup").json()
    names = [line["name"] for line in recipe["ingredients"] if line["name"]][:10]
    ada.post("/me/pantry/items", {"items": [{"name": name} for name in names]})
    body = {"recipes": [{"slug": "lentil-soup"}], "use_pantry": True}

    seen = ada.post("/basket", body).json()["lines"]
    told = call(browser, create(ada, READ), "/basket", body).json()["lines"]

    assert "pantry" in {line["at_home"] for line in seen}
    assert "pantry" not in {line["at_home"] for line in told}


def test_help_in_the_kitchen_needs_the_scope_of_the_assistant(join: Join, browser: Browser) -> None:
    ada = join()
    missing = f"/assistant/kitchen-help/{uuid4()}"
    reads, runs = create(ada, HOUSEHOLD), create(ada, RUN)

    assert error_code(call(browser, reads, missing)) == "scope_missing"
    assert error_code(call(browser, runs, missing)) == "not_found"
    # Keeping the recipe writes a draft: it needs its own permission.
    assert error_code(call(browser, runs, f"{missing}/save", {"x": 1})) == "scope_missing"
