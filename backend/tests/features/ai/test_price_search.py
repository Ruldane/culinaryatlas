"""F47: the model of the site looks for prices on the web. Only what a page showed is kept."""

from typing import Any

import pytest
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.ai.providers.base import ModelError, Web
from tests.features.ai.conversation import Scripted
from tests.features.browser import Browser, error_code
from tests.features.catalog.recipes import AddRecipe
from tests.features.mailbox import Mailbox
from tests.features.people import Join
from tests.features.shops.test_shops import BASKET, FLOUR, note, open_shop

SEARCHES = "/assistant/price-searches"
PAGE = "https://shop.example/eggs"


@pytest.fixture(autouse=True)
def cookbook(add_recipe: AddRecipe) -> None:
    add_recipe(
        title="Pancakes",
        servings=2,
        ingredients=[{"name": "flour", "quantity": "200", "unit": "g"}, {"name": "eggs"}],
    )


def found(**changes: Any) -> dict[str, Any]:  # noqa: ANN401
    return {
        "food": "eggs",
        "product": "Twelve free range eggs",
        "price": 3.49,
        "currency": "EUR",
        "quantity": 12,
        "unit": None,
        "loose": False,
        "basis": "shop",
        "source": PAGE,
    } | changes


def ask(person: Browser, shop: str) -> Any:  # noqa: ANN401
    return person.post(SEARCHES, {"shop_id": shop.rpartition("/")[2], "basket": BASKET})


def read(person: Browser, asked: Any, mailbox: Mailbox) -> Any:  # noqa: ANN401
    assert asked.status_code == 202, asked.text
    mailbox.deliver()
    return person.get(f"{SEARCHES}/{asked.json()['id']}").json()


def test_the_missing_prices_are_found_with_their_page(join: Join, mailbox: Mailbox) -> None:
    ada = join()
    shop = open_shop(ada)
    note(ada, shop, FLOUR)
    mailbox.model = model = Scripted({"prices": [found()]}, sources=[PAGE])

    answer = read(ada, ask(ada, shop), mailbox)

    # Only what has no price is asked for, and nothing says who asks.
    assert model.asked == [
        (
            "find_prices",
            {
                "shop": "Corner Market",
                "place": "Lyon",
                "country": "FR",
                "currency": "EUR",
                "foods": [{"food": "eggs", "needed": ""}],
            },
        )
    ]
    assert model.webs == [Web("FR", 2)]
    assert (answer["status"], answer["found"], answer["not_found"]) == ("succeeded", ["eggs"], [])
    eggs = ada.post(f"{shop}/estimate", BASKET).json()["foods"][0]
    assert (eggs["cost"], eggs["price"]["found_by"], eggs["price"]["source"]) == (
        "3.49",
        "assistant",
        PAGE,
    )


@pytest.mark.parametrize(
    "wrong",
    [
        # An address that no search gave was made up.
        {"source": "https://shop.example/another"},
        {"source": "http://shop.example/eggs"},
        {"currency": "USD"},
        {"price": 0},
        {"quantity": -1},
        {"food": "caviar"},
        {"product": "buy at www.shop.example"},
    ],
)
def test_a_price_that_no_page_proves_is_dropped(
    wrong: dict[str, Any], join: Join, mailbox: Mailbox, db: Session
) -> None:
    ada = join()
    shop = open_shop(ada)
    note(ada, shop, FLOUR)
    mailbox.model = Scripted({"prices": [found(**wrong)]}, sources=[PAGE])

    answer = read(ada, ask(ada, shop), mailbox)

    assert (answer["status"], answer["found"], answer["not_found"]) == ("succeeded", [], ["eggs"])
    assert db.execute(text("SELECT count(*) FROM shop_prices")).scalar_one() == 1


def test_a_second_click_does_not_pay_twice(join: Join, mailbox: Mailbox) -> None:
    ada = join()
    shop = open_shop(ada)
    mailbox.model = model = Scripted({"prices": []})

    first, second = ask(ada, shop).json(), ask(ada, shop).json()
    mailbox.deliver()

    assert first["id"] == second["id"]
    assert len(model.asked) == 1


def test_a_basket_that_has_its_prices_asks_nothing(join: Join) -> None:
    ada = join()
    shop = open_shop(ada)
    note(ada, shop, FLOUR, FLOUR | {"food": "eggs", "unit": None, "quantity": "12"})

    assert error_code(ask(ada, shop)) == "prices_known"


def test_a_search_that_fails_says_why(join: Join, mailbox: Mailbox) -> None:
    ada = join()
    shop = open_shop(ada)
    mailbox.model = Scripted(ModelError("model_unavailable"))

    answer = read(ada, ask(ada, shop), mailbox)

    assert (answer["status"], answer["error"]) == ("failed", "model_unavailable")


def test_a_shop_closed_in_the_meantime_receives_nothing(join: Join, mailbox: Mailbox) -> None:
    ada = join()
    shop = open_shop(ada)
    asked = ask(ada, shop)
    ada.delete(shop)
    mailbox.model = model = Scripted({"prices": []})

    assert read(ada, asked, mailbox)["error"] == "shop_gone"
    assert model.asked == []


def test_a_search_belongs_to_one_person(join: Join) -> None:
    ada, bob = join(), join("bob")
    shop = open_shop(ada)
    asked = ask(ada, shop).json()["id"]

    assert bob.get(f"{SEARCHES}/{asked}").status_code == 404
    assert ada.get(f"/assistant/kitchen-help/{asked}").status_code == 404
    assert ask(bob, shop).status_code == 404
