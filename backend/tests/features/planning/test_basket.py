"""F37: push recipes to a basket, and leave with a list or a PDF."""

from collections.abc import Callable
from datetime import date
from typing import Any

import pytest
from sqlalchemy.orm import Session

from app.modules.catalog.models import Recipe
from app.modules.catalog.publication import retract
from app.modules.planning.aisles import Aisle, find_aisle
from app.modules.planning.basket import BasketAnswer, BasketDish, BasketLine
from app.modules.planning.basket_pdf import draw_basket
from tests.features.browser import Browser, error_code
from tests.features.catalog.recipes import AddRecipe
from tests.features.people import Join

BASKET, PDF = "/basket", "/basket/pdf"
TODAY = {"today": "2027-01-04"}


@pytest.fixture(autouse=True)
def cookbook(add_recipe: AddRecipe) -> list[Recipe]:
    pancakes = add_recipe(
        title="Pancakes",
        servings=2,
        ingredients=[
            {"name": "flour", "quantity": "200", "unit": "g"},
            {"name": "eggs", "quantity": "3"},
            {"name": "salt"},
        ],
    )
    soup = add_recipe(
        title="Leek soup",
        servings=4,
        ingredients=[
            {"name": "leeks", "quantity": "2"},
            {"name": "flour", "quantity": "50", "unit": "g"},
            {"name": "water", "quantity": "1", "unit": "l"},
        ],
    )
    return [pancakes, soup]


def _basket(*recipes: tuple[str, int | None]) -> dict[str, Any]:
    return {"recipes": [{"slug": slug, "servings": servings} for slug, servings in recipes]}


BOTH = _basket(("pancakes", 4), ("leek-soup", None))


def test_a_visitor_sees_what_to_buy_by_aisle(browser: Browser) -> None:
    answer = browser.post(BASKET, BOTH)

    assert answer.status_code == 200, answer.text
    lines = [
        (line["aisle"], line["name"], line["quantity"], line["unit"], line["at_home"])
        for line in answer.json()["lines"]
    ]
    assert lines == [
        ("produce", "leeks", "2", None, None),
        ("dairy", "eggs", "6", None, None),
        ("pantry", "flour", "450", "g", None),
        ("spices", "salt", None, None, "staple"),
    ]
    assert answer.json()["dishes"] == [
        {"slug": "pancakes", "title": "Pancakes", "servings": 4},
        {"slug": "leek-soup", "title": "Leek soup", "servings": 4},
    ]


def test_the_list_is_a_real_pdf_in_both_languages(browser: Browser) -> None:
    for language in ("en", "fr"):
        answer = browser.post(PDF, BOTH, params=TODAY | {"language": language})

        assert answer.status_code == 200, answer.text
        assert answer.headers["content-type"] == "application/pdf"
        assert 'filename="shopping-list-2027-01-04.pdf"' in answer.headers["content-disposition"]
        assert answer.content.startswith(b"%PDF-")
        assert answer.content.rstrip().endswith(b"%%EOF")


def test_the_pantry_of_the_person_counts(join: Join) -> None:
    ada = join()
    ada.post("/me/pantry/items", {"items": [{"name": "flour", "quantity": "1", "unit": "kg"}]})

    with_pantry = ada.post(BASKET, BOTH).json()["lines"]
    without = ada.post(BASKET, BOTH | {"use_pantry": False}).json()["lines"]

    def at_home(lines: list[dict[str, Any]]) -> list[str]:
        return [line["name"] for line in lines if line["at_home"] == "pantry"]

    assert (at_home(with_pantry), at_home(without)) == (["flour"], [])


def test_a_basket_becomes_a_shopping_list(join: Join, browser: Browser) -> None:
    ada = join()
    path = "/me/shopping-lists/from-basket"

    kept = ada.post(path, BOTH | {"name": "Saturday"}).json()

    assert kept["name"] == "Saturday"
    assert {item["name"] for item in kept["items"]} == {"flour", "eggs", "salt", "leeks"}
    assert ada.get(f"/me/shopping-lists/{kept['id']}").json() == kept
    assert browser.post(path, BOTH | {"name": "Saturday"}).status_code == 401
    assert error_code(ada.post(path, _basket(("nothing", 2)) | {"name": "x"})) == "basket_empty"


def test_a_hidden_recipe_leaves_the_basket(
    browser: Browser,
    cookbook: list[Recipe],
    db: Session,
    scalar: Callable[..., Any],
) -> None:
    retract(db, db.merge(cookbook[0]))
    db.commit()

    answer = browser.post(BASKET, BOTH).json()

    assert answer["gone"] == ["pancakes"]
    assert [dish["slug"] for dish in answer["dishes"]] == ["leek-soup"]
    # Nothing about a basket is kept.
    assert scalar("SELECT count(*) FROM shopping_lists") == 0


@pytest.mark.parametrize("recipes", [[], [{"slug": "pancakes", "servings": 0}], [{}]])
def test_a_wrong_basket_is_refused(browser: Browser, recipes: list[dict[str, Any]]) -> None:
    assert browser.post(BASKET, {"recipes": recipes}).status_code == 422


def test_a_very_long_list_goes_on_to_other_pages() -> None:
    line = BasketLine(
        name="a very long name of an ingredient that needs several lines " * 2,
        quantity=None,
        unit=None,
        sources=["Phở bò", "Türk usulü çorba", "Ndolé", "x" * 200],
        at_home=None,
        aisle=Aisle.OTHER,
    )
    dishes = [BasketDish(slug=str(n), title="Long title " * 10, servings=4) for n in range(30)]

    content = draw_basket(
        BasketAnswer(dishes=dishes, lines=[line] * 80, gone=[]), "en", date(2027, 1, 4)
    )

    assert content.count(b"/Type /Page\n") >= 5


@pytest.mark.parametrize(
    ("name", "aisle"),
    [
        ("red onions", "produce"),
        ("beef brisket", "meat"),
        ("chicken stock", "pantry"),
        ("smoked salmon", "fish"),
        ("coconut milk", "pantry"),
        ("Greek yogurt", "dairy"),
        ("ground cumin", "spices"),
        ("dry white wine", "drinks"),
        ("xanthan", "other"),
    ],
)
def test_foods_are_where_a_shop_has_them(name: str, aisle: str) -> None:
    assert find_aisle(name) == aisle
