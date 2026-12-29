"""F47: the shops of a person, and what a basket costs there, roughly."""

from typing import Any

import pytest
from sqlalchemy import text
from sqlalchemy.orm import Session

from tests.features.accounts.test_api_tokens import FILL, HOUSEHOLD, READ, call, create
from tests.features.browser import Browser, error_code
from tests.features.catalog.recipes import AddRecipe
from tests.features.people import Join

SHOPS = "/me/shops"
SHOP = {"name": "Corner Market", "place": "Lyon", "country": "FR", "currency": "EUR"}
BASKET: dict[str, Any] = {"recipes": [{"slug": "pancakes", "servings": 4}]}
FLOUR: dict[str, Any] = {
    "food": "flour",
    "price": "1.20",
    "quantity": "1",
    "unit": "kg",
    "product": "Wheat flour",
    "source": "https://shop.example/flour",
}


@pytest.fixture(autouse=True)
def cookbook(add_recipe: AddRecipe) -> None:
    add_recipe(
        title="Pancakes",
        servings=2,
        ingredients=[
            {"name": "flour", "quantity": "200", "unit": "g"},
            {"name": "eggs", "quantity": "3"},
            {"name": "salt"},
        ],
    )


def open_shop(person: Browser, **changes: str) -> str:
    response = person.post(SHOPS, SHOP | changes)
    assert response.status_code == 201, response.text
    return f"{SHOPS}/{response.json()['id']}"


def note(person: Browser, shop: str, *prices: dict[str, Any]) -> Any:  # noqa: ANN401
    response = person.post(f"{shop}/prices", {"prices": prices})
    assert response.status_code == 200, response.text
    return response.json()


def test_a_basket_has_a_price_and_says_what_it_does_not_know(join: Join) -> None:
    ada = join()
    shop = open_shop(ada)

    assert note(ada, shop, FLOUR) == {"noted": ["flour"], "kept": []}
    answer = ada.post(f"{shop}/estimate", BASKET).json()

    # Salt is a staple: it is probably at home, so it is neither counted nor missing.
    assert answer["missing"] == [{"name": "eggs", "needed": "6"}]
    (flour,) = answer["foods"]
    assert (flour["name"], flour["packs"], flour["cost"], flour["used"]) == (
        "flour",
        1,
        "1.2",
        "0.48",
    )
    assert (answer["total"], answer["used"]) == ("1.2", "0.48")
    assert answer["shop"]["name"] == "Corner Market"
    price = flour["price"]
    assert (price["found_by"], price["old"], price["basis"]) == ("person", False, "shop")
    assert price["source"] == "https://shop.example/flour"


def test_a_price_noted_again_replaces_the_first(join: Join) -> None:
    ada = join()
    shop = open_shop(ada)
    note(ada, shop, FLOUR)
    # The same food in the plural, by hand, without a page.
    note(ada, shop, FLOUR | {"food": "Flours", "price": "2", "source": None})

    answer = ada.post(f"{shop}/estimate", BASKET).json()

    assert (answer["total"], answer["foods"][0]["price"]["source"]) == ("2", None)


def test_an_old_price_still_counts_and_says_its_age(join: Join, db: Session) -> None:
    ada = join()
    shop = open_shop(ada)
    note(ada, shop, FLOUR)
    db.execute(text("UPDATE shop_prices SET found_on = now() - interval '61 days'"))
    db.commit()

    answer = ada.post(f"{shop}/estimate", BASKET).json()

    assert (answer["total"], answer["foods"][0]["price"]["old"]) == ("1.2", True)


def test_a_wrong_price_can_be_forgotten(join: Join) -> None:
    ada = join()
    shop = open_shop(ada)
    note(ada, shop, FLOUR)
    price = ada.post(f"{shop}/estimate", BASKET).json()["foods"][0]["price"]["id"]

    assert ada.delete(f"{shop}/prices/{price}").status_code == 204
    assert ada.post(f"{shop}/estimate", BASKET).json()["total"] == "0"
    assert error_code(ada.delete(f"{shop}/prices/{price}")) == "not_found"


def test_shops_belong_to_one_person(join: Join) -> None:
    ada, bob = join(), join("bob")
    shop = open_shop(ada)

    assert bob.get(SHOPS).json() == {"items": [], "can_search": True}
    for answer in (
        bob.post(f"{shop}/estimate", BASKET),
        bob.post(f"{shop}/prices", {"prices": [FLOUR]}),
        bob.delete(shop),
    ):
        assert (answer.status_code, error_code(answer)) == (404, "not_found")
    assert [one["name"] for one in ada.get(SHOPS).json()["items"]] == ["Corner Market"]


def test_a_shop_leaves_with_its_prices(join: Join, db: Session) -> None:
    ada = join()
    shop = open_shop(ada)
    note(ada, shop, FLOUR)

    assert ada.delete(shop).status_code == 204
    assert db.execute(text("SELECT count(*) FROM shop_prices")).scalar_one() == 0


def test_the_same_shop_is_not_added_twice_and_ten_are_enough(join: Join) -> None:
    ada = join()
    first = open_shop(ada)
    again = ada.post(SHOPS, SHOP | {"name": "corner market"})

    assert f"{SHOPS}/{again.json()['id']}" == first
    for number in range(9):
        open_shop(ada, name=f"Shop {number}")
    assert error_code(ada.post(SHOPS, SHOP | {"name": "One more"})) == "too_many_shops"


@pytest.mark.parametrize(
    "change",
    [{"country": "XX"}, {"currency": "euro"}, {"name": " "}, {"name": "see www.a.example"}],
)
def test_a_shop_that_makes_no_sense_is_refused(change: dict[str, str], join: Join) -> None:
    assert join().post(SHOPS, SHOP | change).status_code == 422


@pytest.mark.parametrize(
    "change",
    [
        {"price": "0"},
        {"price": "1.234"},
        {"quantity": "0"},
        {"unit": "bag"},
        {"source": "http://shop.example/flour"},
        {"source": "https://me:secret@shop.example/"},
        {"source": "javascript:alert(1)"},
        {"product": "see https://a.example"},
    ],
)
def test_a_price_that_makes_no_sense_is_refused(change: dict[str, Any], join: Join) -> None:
    ada = join()
    shop = open_shop(ada)

    assert ada.post(f"{shop}/prices", {"prices": [FLOUR | change]}).status_code == 422


def test_a_program_notes_what_it_found_with_its_page(join: Join, browser: Browser) -> None:
    ada = join()
    shop = open_shop(ada)
    token = create(ada, READ, HOUSEHOLD, FILL)
    eggs = FLOUR | {"food": "eggs", "price": "3", "quantity": "12", "unit": None}

    missing = call(browser, token, f"{shop}/estimate", BASKET).json()["missing"]
    refused = call(browser, token, f"{shop}/prices", {"prices": [eggs | {"source": None}]})
    noted = call(browser, token, f"{shop}/prices", {"prices": [eggs]})

    assert [food["name"] for food in missing] == ["eggs", "flour"]
    assert (refused.status_code, error_code(refused)) == (422, "source_needed")
    assert noted.json() == {"noted": ["eggs"], "kept": []}
    foods = ada.post(f"{shop}/estimate", BASKET).json()["foods"]
    assert foods[0]["price"]["found_by"] == "program"


def test_a_program_does_not_replace_the_price_that_the_person_read(
    join: Join, browser: Browser
) -> None:
    ada = join()
    shop = open_shop(ada)
    note(ada, shop, FLOUR)
    token = create(ada, HOUSEHOLD, FILL)

    noted = call(browser, token, f"{shop}/prices", {"prices": [FLOUR | {"price": "9"}]})

    assert noted.json() == {"noted": [], "kept": ["flour"]}
    assert ada.post(f"{shop}/estimate", BASKET).json()["total"] == "1.2"


def test_the_estimate_goes_on_paper(join: Join) -> None:
    ada = join()
    shop = open_shop(ada)
    note(ada, shop, FLOUR)
    query = {"today": "2027-01-04", "shop": shop.rpartition("/")[2]}

    priced = ada.post("/basket/pdf", BASKET, params=query)
    plain = ada.post("/basket/pdf", BASKET, params={"today": "2027-01-04"})
    stranger = join("bob").post("/basket/pdf", BASKET, params=query)

    assert priced.content.startswith(b"%PDF")
    assert priced.content != plain.content
    assert stranger.status_code == 404


def test_a_visitor_has_no_shop(browser: Browser) -> None:
    assert browser.get(SHOPS).status_code == 401
