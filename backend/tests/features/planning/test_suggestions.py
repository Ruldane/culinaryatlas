"""F25: recipes that a person may like, and why."""

from typing import Any

from tests.features.browser import Browser
from tests.features.catalog.recipes import AddRecipe
from tests.features.people import Join

PATH = "/me/suggestions"


def _cookbook(add_recipe: AddRecipe) -> None:
    lines = [{"name": "chickpeas"}, {"name": "salt"}]
    add_recipe(title="Harira", countries=["MA"], terms=[], ingredients=lines)
    add_recipe(title="Hummus", countries=["LB"], terms=[], ingredients=lines)
    add_recipe(title="Msemen", countries=["MA"], terms=[], ingredients=[{"name": "semolina"}])
    add_recipe(title="Ceviche", countries=["PE"], terms=[], ingredients=[{"name": "fish"}])


def _read(person: Browser) -> tuple[bool, list[tuple[str, dict[str, Any]]]]:
    answer = person.get(PATH).json()
    found = [(item["recipe"]["title"], item["reason"]) for item in answer["items"]]
    return answer["personal"], found


def test_nothing_is_personal_without_consent(join: Join, add_recipe: AddRecipe) -> None:
    _cookbook(add_recipe)
    ada = join()
    ada.put("/me/favorites/harira")

    personal, found = _read(ada)

    assert not personal
    assert [title for title, _ in found] == ["Ceviche", "Msemen", "Hummus", "Harira"]
    assert {reason["kind"] for _, reason in found} == {"new"}


def test_what_a_person_keeps_brings_similar_recipes(join: Join, add_recipe: AddRecipe) -> None:
    _cookbook(add_recipe)
    ada = join()
    ada.patch("/me/preferences", {"personal_suggestions": True})
    assert {reason["kind"] for _, reason in _read(ada)[1]} == {"new"}

    ada.put("/me/favorites/harira")

    personal, found = _read(ada)
    assert personal
    assert found == [
        ("Msemen", {"kind": "country", "name": "Morocco", "because": "Harira"}),
        ("Hummus", {"kind": "food", "name": "chickpea", "because": "Harira"}),
        ("Ceviche", {"kind": "new", "name": None, "because": None}),
    ]


def test_what_is_left_out_is_never_suggested(join: Join, add_recipe: AddRecipe) -> None:
    _cookbook(add_recipe)
    ada = join()
    ada.patch("/me/preferences", {"excluded_groups": ["fish"], "personal_suggestions": True})

    assert "Ceviche" not in [title for title, _ in _read(ada)[1]]


def test_the_taste_of_one_person_stays_private(
    join: Join, add_recipe: AddRecipe, browser: Browser
) -> None:
    _cookbook(add_recipe)
    for handle in ("ada", "bob"):
        join(handle).patch("/me/preferences", {"personal_suggestions": True})
    ada = join("eve")
    ada.put("/me/favorites/harira")

    assert {reason["kind"] for _, reason in _read(join("dan"))[1]} == {"new"}
    assert browser.get(PATH).status_code == 401
