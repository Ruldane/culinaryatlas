"""F29 and F30: use what expires first, and buy the one thing that opens the most recipes."""

from datetime import date, timedelta

from tests.features.browser import Browser
from tests.features.catalog.recipes import AddRecipe
from tests.features.people import Join

TODAY = date.today()
WASTE, BUYS = "/me/ideas/waste", "/me/ideas/next-buys"


def _day(days: int) -> str:
    return str(TODAY + timedelta(days=days))


def _cookbook(add_recipe: AddRecipe) -> None:
    for title, *lines in (
        ("Spinach pie", "spinach", "egg", "flour"),
        ("Fish soup", "cod", "potato", "salt"),
        ("Potato gratin", "potato", "cream"),
        ("Omelet", "egg", "butter"),
    ):
        add_recipe(title=title, terms=[], ingredients=[{"name": line} for line in lines])


def _fill(person: Browser, **foods: int | None) -> None:
    items = [
        {"name": name.replace("_", " ")} | ({"expires_on": _day(days)} if days is not None else {})
        for name, days in foods.items()
    ]
    answer = person.post("/me/pantry/items", {"items": items})
    assert answer.status_code in (200, 201, 204), answer.text


def _waste(person: Browser, days: int = 3) -> dict[str, list[dict[str, object]]]:
    answer = person.get(WASTE, params={"start": _day(0), "days": days})
    assert answer.status_code == 200, answer.text
    return answer.json()  # type: ignore[no-any-return]


def test_what_expires_first_is_cooked_first(join: Join, add_recipe: AddRecipe) -> None:
    _cookbook(add_recipe)
    ada = join()
    _fill(ada, spinach=2, cod=0, egg=6, flour=None, potato=None)

    plan = _waste(ada)

    found = [
        (idea["day"], idea["match"]["recipe"]["title"], [food["name"] for food in idea["saves"]])  # type: ignore[index]
        for idea in plan["ideas"]
    ]
    assert found == [
        (_day(0), "Fish soup", ["cod"]),
        (_day(1), "Spinach pie", ["spinach", "egg"]),
    ]
    assert plan["left"] == []
    # Only a proposal.
    planned = ada.get("/me/meal-plan", params={"start": _day(0), "end": _day(6)}).json()
    assert planned["items"] == []


def test_a_planned_evening_is_kept_and_what_nothing_uses_is_told(
    join: Join, add_recipe: AddRecipe
) -> None:
    _cookbook(add_recipe)
    ada = join()
    _fill(ada, cod=1, papaya=1)
    ada.post("/me/meal-plan/entries", {"slug": "omelet", "day": _day(0), "slot": "dinner"})

    plan = _waste(ada)

    assert [idea["day"] for idea in plan["ideas"]] == [_day(1)]
    assert [food["name"] for food in plan["left"]] == ["papaya"]


def test_a_food_is_never_planned_after_its_date(join: Join, add_recipe: AddRecipe) -> None:
    _cookbook(add_recipe)
    ada = join()
    _fill(ada, cod=0)
    ada.post("/me/meal-plan/entries", {"slug": "omelet", "day": _day(0), "slot": "dinner"})

    plan = _waste(ada)

    assert plan["ideas"] == []
    assert [food["name"] for food in plan["left"]] == ["cod"]


def test_the_plan_respects_what_the_person_leaves_out(join: Join, add_recipe: AddRecipe) -> None:
    _cookbook(add_recipe)
    ada = join()
    _fill(ada, egg=3)
    ada.patch("/me/preferences", {"excluded_groups": ["gluten", "milk"]})

    assert _waste(ada)["ideas"] == []


def test_without_dates_there_is_nothing_to_save(join: Join, browser: Browser) -> None:
    ada = join()
    _fill(ada, egg=None)

    assert _waste(ada) == {"ideas": [], "left": []}
    assert browser.get(WASTE, params={"start": _day(0)}).status_code == 401


def test_one_purchase_opens_the_most_recipes(join: Join, add_recipe: AddRecipe) -> None:
    _cookbook(add_recipe)
    ada = join()
    _fill(ada, potato=None, spinach=None, flour=None, butter=None)

    answer = ada.get(BUYS).json()

    assert answer["ready"] == 0
    first, *others = answer["items"]
    assert (first["name"], first["count"]) == ("egg", 2)
    assert {recipe["title"] for recipe in first["recipes"]} == {"Spinach pie", "Omelet"}
    assert [buy["name"] for buy in others] == ["cream", "fish"]


def test_what_is_ready_is_counted_and_an_empty_pantry_says_nothing(
    join: Join, add_recipe: AddRecipe
) -> None:
    _cookbook(add_recipe)
    ada, bob = join(), join("bob")
    _fill(ada, egg=None, butter=None)

    assert ada.get(BUYS).json()["ready"] == 1
    assert bob.get(BUYS).json() == {"ready": 0, "items": []}
