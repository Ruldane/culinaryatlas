import pytest
from sqlalchemy.orm import Session

from app.modules.catalog.publication import retract
from tests.features.browser import Browser, error_code
from tests.features.catalog.recipes import AddRecipe

SOUP = {
    "title": "Bœuf & leek soup",
    "description": "For a cold evening.",
    "countries": ["FR"],
    "terms": [{"kind": "region", "name": "Brittany", "country": "FR"}],
    "ingredients": [{"name": "leeks", "ingredient": "Leek", "quantity": "3"}],
    "total_minutes": 30,
    "prep_minutes": None,
    "cook_minutes": None,
    "difficulty": "medium",
    "course": "soup",
}
UNTIMED = {
    "title": "Crêpes",
    "description": "Thin.",
    "countries": ["FR", "BE"],
    "terms": [],
    "ingredients": [{"name": "eggs", "ingredient": "Egg", "quantity": "3"}],
    **dict.fromkeys(["total_minutes", "prep_minutes", "cook_minutes", "difficulty", "course"]),
}


@pytest.fixture(autouse=True)
def three_recipes(add_recipe: AddRecipe) -> None:
    add_recipe()
    add_recipe(**SOUP)
    add_recipe(**UNTIMED)


def titles(browser: Browser, query: str = "") -> list[str]:
    response = browser.get(f"/recipes?{query}")
    assert response.status_code == 200, response.text
    return [item["title"] for item in response.json()["items"]]


def test_lists_the_newest_first(browser: Browser) -> None:
    assert titles(browser) == ["Crêpes", "Bœuf & leek soup", "Chicken tagine"]


@pytest.mark.parametrize(
    ("words", "found"),
    [
        ("tagine", ["Chicken tagine"]),
        ("CREPES", ["Crêpes"]),
        ("soups", ["Bœuf & leek soup"]),
        ("leek", ["Bœuf & leek soup"]),
        ("morocco", ["Chicken tagine"]),
        ("brittany", ["Bœuf & leek soup"]),
        ("tajine", ["Chicken tagine"]),
        ("chiken", ["Chicken tagine"]),
        ("evening", ["Bœuf & leek soup"]),
        ("pizza", []),
        ("' OR 1=1 --", []),
        ("%25", []),
    ],
)
def test_finds_words_accents_and_small_mistakes(
    browser: Browser, words: str, found: list[str]
) -> None:
    assert titles(browser, f"query={words}") == found


def test_similar_words_only_count_when_nothing_matches(
    browser: Browser, add_recipe: AddRecipe
) -> None:
    cream = {"name": "sour cream", "ingredient": "Sour cream"}
    add_recipe(title="Pie", terms=[], ingredients=[cream])

    exact = browser.get("/recipes?query=soup").json()
    close = browser.get("/recipes?query=tajine").json()

    assert (exact["total"], exact["approximate"]) == (1, False)
    assert (close["total"], close["approximate"]) == (1, True)
    assert browser.get("/recipes?query=pizza").json()["approximate"] is False


def test_a_title_ranks_above_an_ingredient(browser: Browser, add_recipe: AddRecipe) -> None:
    add_recipe(title="Lemon cake", ingredients=[{"name": "lemons", "ingredient": "Lemon"}])
    add_recipe(title="Fish pie", ingredients=[{"name": "a lemon", "ingredient": "Lemon"}])

    assert titles(browser, "query=lemon")[0] == "Lemon cake"


@pytest.mark.parametrize(
    ("filters", "found"),
    [
        ("country=FR", ["Crêpes", "Bœuf & leek soup"]),
        ("country=BE", ["Crêpes"]),
        ("country=IS", []),
        ("term=brittany", ["Bœuf & leek soup"]),
        ("ingredient=Egg", ["Crêpes"]),
        ("ingredient=lemon&ingredient=chicken", ["Chicken tagine"]),
        ("ingredient=lemon&ingredient=egg", []),
        ("difficulty=medium", ["Bœuf & leek soup"]),
        ("country=FR&query=leek", ["Bœuf & leek soup"]),
    ],
)
def test_filters_combine(browser: Browser, filters: str, found: list[str]) -> None:
    assert titles(browser, filters) == found


def test_a_recipe_without_time_never_passes_a_time_filter(browser: Browser) -> None:
    assert titles(browser, "max_time=30") == ["Bœuf & leek soup"]
    assert "Crêpes" not in titles(browser, "max_time=10000")


@pytest.mark.parametrize(
    "bad", ["max_time=0", "max_time=soon", "country=France", "difficulty=heroic", "limit=1000"]
)
def test_refuses_filters_that_make_no_sense(browser: Browser, bad: str) -> None:
    response = browser.get(f"/recipes?{bad}")

    assert (response.status_code, error_code(response)) == (422, "invalid_request")


@pytest.mark.parametrize("query", ["", "query=chicken&"])
def test_pages_never_repeat_or_skip_when_recipes_arrive(
    browser: Browser, add_recipe: AddRecipe, query: str
) -> None:
    for number in range(4):
        add_recipe(title=f"Chicken {number}")
    expected = titles(browser, f"{query}limit=50")

    page = browser.get(f"/recipes?{query}limit=2").json()
    seen = [item["title"] for item in page["items"]]
    assert page["total"] == len(expected)
    add_recipe(title="Newer than all")
    while page["next_cursor"]:
        page = browser.get(f"/recipes?{query}limit=2&cursor={page['next_cursor']}").json()
        seen += [item["title"] for item in page["items"]]

    # By rank, the newcomer can have its own place further down. It must not move the others.
    assert [title for title in seen if title != "Newer than all"] == expected


@pytest.mark.parametrize("cursor", ["nonsense", "e30", "WyJhIiwiYiJd", "%00"])
def test_refuses_a_broken_cursor(browser: Browser, cursor: str) -> None:
    response = browser.get(f"/recipes?cursor={cursor}")

    assert (response.status_code, error_code(response)) == (400, "cursor_invalid")


def test_hidden_recipes_appear_nowhere(
    browser: Browser, add_recipe: AddRecipe, db: Session
) -> None:
    retract(db, add_recipe(title="Withdrawn stew", countries=["IS"]))
    db.commit()
    add_recipe(title="Unpublished stew", countries=["IS"], published=False)

    assert titles(browser, "query=stew") == []
    assert titles(browser, "country=IS") == []
    assert browser.get("/countries/IS").json()["recipe_count"] == 0
    assert "Withdrawn stew" not in titles(browser)


def test_lists_every_country_with_its_recipes(browser: Browser) -> None:
    countries = {item["code"]: item for item in browser.get("/countries").json()["items"]}

    assert len(countries) > 240
    assert countries["FR"] == {
        "code": "FR",
        "name": "France",
        "continent": "Europe",
        "recipe_count": 2,
    }
    assert countries["IS"]["recipe_count"] == 0


def test_a_country_lists_the_regions_and_specialties_of_its_recipes(browser: Browser) -> None:
    country = browser.get("/countries/FR").json()

    assert country["name"] == "France"
    assert country["terms"] == [
        {"kind": "region", "slug": "brittany", "name": "Brittany", "recipe_count": 1}
    ]
    assert error_code(browser.get("/countries/ZZ")) == "not_found"


def test_lists_only_what_can_be_found(browser: Browser) -> None:
    regions = browser.get("/regions").json()["items"]
    specialties = browser.get("/specialties").json()["items"]
    ingredients = browser.get("/ingredients").json()["items"]

    assert [term["slug"] for term in regions] == ["brittany"]
    assert [term["slug"] for term in specialties] == ["tagine"]
    assert browser.get("/cuisines").json() == {"items": []}
    assert {"slug": "leek", "name": "Leek"} in ingredients


def test_one_address_cannot_search_without_end(browser: Browser) -> None:
    codes = {browser.get("/recipes?query=soup").status_code for _ in range(240)}

    assert codes == {200}
    assert browser.get("/recipes?query=soup").status_code == 429
    # Reading the atlas costs little, and stays open.
    assert browser.get("/recipes").status_code == 200


BREAD = {
    "title": "Flatbread",
    "description": "In a dry pan.",
    "countries": ["IN"],
    "terms": [],
    "course": "bread",
    "ingredients": [{"name": "flour"}, {"name": "salt"}],
    "prep_minutes": 10,
    "cook_minutes": 5,
    "total_minutes": 15,
}


@pytest.mark.parametrize(
    ("filters", "found"),
    [
        ("course=bread", ["Flatbread"]),
        ("course=dessert", []),
        ("min_time=60", ["Chicken tagine"]),
        ("min_time=20&max_time=60", ["Bœuf & leek soup"]),
        ("max_prep=15", ["Flatbread"]),
        ("max_ingredients=2", ["Flatbread", "Crêpes", "Bœuf & leek soup"]),
        ("without_group=meat&without_group=fish", ["Flatbread", "Crêpes", "Bœuf & leek soup"]),
        ("without_group=eggs&course=bread", ["Flatbread"]),
    ],
)
def test_narrows_by_what_a_cook_has_in_mind(
    browser: Browser, add_recipe: AddRecipe, filters: str, found: list[str]
) -> None:
    add_recipe(**BREAD)

    assert titles(browser, filters) == found


def test_the_quickest_come_first_and_the_unknown_times_last(
    browser: Browser, add_recipe: AddRecipe
) -> None:
    add_recipe(**BREAD)
    found: list[str] = []
    cursor = ""
    while cursor is not None:
        page = browser.get(f"/recipes?sort=quickest&limit=1{cursor}").json()
        found += [item["title"] for item in page["items"]]
        cursor = f"&cursor={page['next_cursor']}" if page["next_cursor"] else None

    assert found == ["Flatbread", "Bœuf & leek soup", "Chicken tagine", "Crêpes"]


def test_the_quickest_come_first_among_the_words_too(
    browser: Browser, add_recipe: AddRecipe
) -> None:
    add_recipe(**BREAD | {"description": "Good with a tagine."})

    assert titles(browser, "query=tagine") == ["Chicken tagine", "Flatbread"]
    assert titles(browser, "query=tagine&sort=quickest") == ["Flatbread", "Chicken tagine"]


def test_a_list_says_what_kind_of_dish_it_is(browser: Browser, add_recipe: AddRecipe) -> None:
    add_recipe(**BREAD)

    items = browser.get("/recipes").json()["items"]

    assert [item["course"] for item in items] == ["bread", None, "soup", "main"]
