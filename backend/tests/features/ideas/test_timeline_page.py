"""F32, through the API."""

from tests.features.browser import Browser
from tests.features.catalog.recipes import AddRecipe

PATH = "/ideas/timeline"


def test_the_dishes_come_back_in_their_order(browser: Browser, add_recipe: AddRecipe) -> None:
    add_recipe()
    add_recipe(title="Rice", steps=[{"instruction": "Boil.", "duration_seconds": 900}])

    timeline = browser.get(PATH, params={"slug": ["rice", "chicken-tagine"]}).json()

    assert [recipe["title"] for recipe in timeline["recipes"]] == ["Rice", "Chicken tagine"]
    assert [step["instruction"] for step in timeline["steps"]] == [
        "Brown the chicken.",
        "Cover and simmer.",
        "Boil.",
    ]
    assert timeline["seconds"] == timeline["steps"][0]["starts_before"] == 4800


def test_a_dish_that_nobody_may_see_is_refused(browser: Browser, add_recipe: AddRecipe) -> None:
    add_recipe(published=False)
    assert browser.get(PATH, params={"slug": "chicken-tagine"}).status_code == 404
    assert browser.get(PATH, params={"slug": [str(n) for n in range(6)]}).status_code == 422
