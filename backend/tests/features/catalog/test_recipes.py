from typing import Any

import pytest
from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.catalog.content import RecipeContent
from app.modules.catalog.models import Ingredient, Origin
from app.modules.catalog.publication import add_version, publish, retract
from tests.features.browser import Browser, error_code
from tests.features.catalog.conftest import TAGINE, AddRecipe


def test_shows_the_whole_recipe(browser: Browser, add_recipe: AddRecipe) -> None:
    add_recipe()

    response = browser.get("/recipes/chicken-tagine")

    assert response.status_code == 200
    recipe = response.json()
    assert recipe["title"] == "Chicken tagine"
    assert (recipe["servings"], recipe["total_minutes"]) == (4, 80)
    assert recipe["countries"] == [{"code": "MA", "name": "Morocco"}]
    assert recipe["terms"] == [{"kind": "specialty", "slug": "tagine", "name": "Tagine"}]
    chicken, lemon, salt = recipe["ingredients"]
    assert (chicken["quantity"], chicken["unit"], chicken["name"]) == (
        "1.2",
        "kg",
        "chicken thighs",
    )
    assert lemon["quantity"] == "0.5"
    assert lemon["text"] == "0.5 preserved lemon"
    assert salt["quantity"] is None
    assert salt["text"] == "Salt, to taste"
    assert [step["duration_seconds"] for step in recipe["steps"]] == [None, 3600]
    assert (recipe["origin"], recipe["source"]) == ("user", None)


def test_countries_keep_their_order(browser: Browser, add_recipe: AddRecipe) -> None:
    add_recipe(countries=["NG", "GH", "SN", "GH"])

    countries = browser.get("/recipes/chicken-tagine").json()["countries"]

    assert [country["code"] for country in countries] == ["NG", "GH", "SN"]


def test_unknown_values_stay_unknown(browser: Browser, add_recipe: AddRecipe) -> None:
    unknown = dict.fromkeys(
        ["servings", "prep_minutes", "cook_minutes", "total_minutes", "difficulty"]
    )
    add_recipe(**unknown)

    recipe = browser.get("/recipes/chicken-tagine").json()

    assert {name: recipe[name] for name in unknown} == unknown


def test_shows_the_source_and_the_license_of_an_import(
    browser: Browser, add_recipe: AddRecipe
) -> None:
    source = {
        "title": "Cookbook:Tagine",
        "url": "https://en.wikibooks.org/wiki/Cookbook:Tagine",
        "attribution": "Wikibooks contributors",
        "license": "CC BY-SA 4.0",
        "license_url": "https://creativecommons.org/licenses/by-sa/4.0/",
        "revision": "4412",
        "retrieved_at": "2026-12-28T10:00:00Z",
        "changes": "Ingredients were split into quantity, unit and name.",
    }
    add_recipe(origin=Origin.IMPORTED, source=source)

    recipe = browser.get("/recipes/chicken-tagine").json()

    assert recipe["origin"] == "imported"
    assert recipe["source"] == source


@pytest.mark.parametrize(
    ("origin", "source"),
    [(Origin.IMPORTED, None), (Origin.USER, "a source"), (Origin.AI, "a source")],
)
def test_the_source_must_agree_with_the_origin(
    add_recipe: AddRecipe, origin: Origin, source: str | None
) -> None:
    value = source and {
        "title": source,
        "url": "https://example.org/",
        "attribution": "Someone",
        "license": "CC0",
        "license_url": "https://example.org/cc0",
        "retrieved_at": "2026-12-28T10:00:00Z",
    }
    with pytest.raises(ValueError, match="source"):
        add_recipe(origin=origin, source=value)


@pytest.mark.parametrize("slug", ["no-such-recipe", "CHICKEN", "chicken-tagine"])
def test_unknown_and_unpublished_recipes_look_the_same(
    browser: Browser, add_recipe: AddRecipe, slug: str
) -> None:
    add_recipe(published=False)

    response = browser.get(f"/recipes/{slug}")

    assert (response.status_code, error_code(response)) == (404, "not_found")


def test_readers_keep_the_old_version_until_the_new_one_is_published(
    browser: Browser, add_recipe: AddRecipe, db: Session
) -> None:
    recipe = add_recipe()
    content = RecipeContent.model_validate(TAGINE | {"title": "Better tagine"})
    version = add_version(db, recipe, content, Origin.USER)
    db.commit()
    assert version.revision == 2
    assert browser.get("/recipes/chicken-tagine").json()["title"] == "Chicken tagine"

    publish(db, recipe, version)
    db.commit()

    # The address stays the same, so links to the recipe keep working.
    assert browser.get("/recipes/chicken-tagine").json()["title"] == "Better tagine"


def test_a_retracted_recipe_disappears(
    browser: Browser, add_recipe: AddRecipe, db: Session
) -> None:
    recipe = add_recipe()
    retract(db, recipe)
    db.commit()

    assert browser.get("/recipes/chicken-tagine").status_code == 404


def test_two_recipes_with_the_same_title_have_their_own_address(
    browser: Browser, add_recipe: AddRecipe
) -> None:
    first, second = add_recipe(), add_recipe()

    assert first.slug == "chicken-tagine"
    assert second.slug.startswith("chicken-tagine-")
    assert browser.get(f"/recipes/{second.slug}").status_code == 200


def test_the_same_ingredient_is_stored_once(add_recipe: AddRecipe, db: Session) -> None:
    add_recipe()
    add_recipe()

    assert db.scalars(select(Ingredient.name).where(Ingredient.slug == "chicken")).all() == [
        "Chicken"
    ]


@pytest.mark.parametrize(
    "change",
    [
        {"steps": []},
        {"ingredients": []},
        {"servings": 0},
        {"difficulty": "heroic"},
        {"total_minutes": 5},
        {"ingredients": [{"name": "salt", "unit": "kg"}]},
        {"ingredients": [{"name": "salt", "quantity": "-1"}]},
        {"ingredients": [{"name": "salt", "quantity": "3", "quantity_max": "2"}]},
        {"countries": ["Morocco"]},
        {"origin": "user"},
    ],
)
def test_refuses_content_that_makes_no_sense(change: dict[str, Any]) -> None:
    with pytest.raises(ValidationError):
        RecipeContent.model_validate(TAGINE | change)
