"""F52 and F53: a receipt fills the pantry and teaches the prices, then a plate has a cost."""

from datetime import UTC, datetime, timedelta
from typing import Any

from app.ai.providers.base import ModelError
from tests.features.accounts.test_api_tokens import FILL, HOUSEHOLD, call, create
from tests.features.ai.conversation import Scripted
from tests.features.browser import Browser, error_code
from tests.features.catalog.recipes import AddRecipe
from tests.features.mailbox import Mailbox
from tests.features.people import Join
from tests.features.pictures import picture

PHOTOS = "/assistant/receipt-images"
RECEIPTS = "/me/receipts"
SHOP = {"name": "Corner Market", "country": "FR", "currency": "EUR"}


def line(name: str, **changes: Any) -> dict[str, Any]:  # noqa: ANN401
    empty = {"product": "", "packs": 1, "quantity": None, "unit": None, "price": None}
    return {"name": name} | empty | {"loose": False} | changes


def day(ago: int = 0) -> str:
    return (datetime.now(UTC).date() - timedelta(days=ago)).isoformat()


def test_a_receipt_is_read_and_nothing_moves_before_a_yes(join: Join, mailbox: Mailbox) -> None:
    ada = join()
    photo = ada.request("POST", PHOTOS, content=picture()).json()
    model = mailbox.model = Scripted(
        {
            "shop": "Corner Market",
            "day": day(2),
            "currency": "EUR",
            "foods": [
                line("milk", product="LAIT  1L", packs=2, quantity=1, unit="l", price=2.3)
                | {"sure": True},
                line("gadget", product="see www.shop.example", price=5) | {"sure": True},
            ],
        }
    )

    mailbox.deliver()

    assert model.asked == [("read_receipt", {})]
    read = ada.get(f"{PHOTOS}/{photo['id']}").json()
    assert read["status"] == "succeeded"
    assert (read["shop"], read["day"], read["currency"]) == ("Corner Market", day(2), "EUR")
    milk, gadget = read["lines"]
    amount = {"packs": 2, "quantity": "1", "unit": "l", "price": "2.30"}
    assert milk == line("milk", product="LAIT 1L", **amount) | {"sure": True}
    assert (gadget["product"], gadget["sure"]) == ("", False)
    assert ada.get("/me/pantry/items").json()["items"] == []
    # A receipt is not a shelf, and a shelf is not a receipt.
    assert ada.get(f"/assistant/ingredient-images/{photo['id']}").status_code == 404
    assert join("eve").get(f"{PHOTOS}/{photo['id']}").status_code == 404


def test_a_receipt_that_cannot_be_read_says_so(join: Join, mailbox: Mailbox) -> None:
    ada = join()
    photo = ada.request("POST", PHOTOS, content=picture()).json()
    mailbox.model = Scripted(ModelError("model_refused"))

    mailbox.deliver()

    read = ada.get(f"{PHOTOS}/{photo['id']}").json()
    assert (read["status"], read["error"], read["lines"]) == ("failed", "model_refused", [])


def test_a_day_that_nobody_can_have_shopped_is_forgotten(join: Join, mailbox: Mailbox) -> None:
    ada = join()
    for written in ("2999-01-01", "31/12", None):
        photo = ada.request("POST", PHOTOS, content=picture()).json()
        mailbox.model = Scripted({"shop": "", "day": written, "currency": None, "foods": []})
        mailbox.deliver()
        assert ada.get(f"{PHOTOS}/{photo['id']}").json()["day"] is None, written


def test_the_pantry_fills_and_the_price_is_that_of_one_pack(
    join: Join, add_recipe: AddRecipe
) -> None:
    add_recipe(
        title="Milk rice",
        servings=4,
        ingredients=[
            {"name": "milk", "quantity": "400", "unit": "ml"},
            {"name": "rice", "quantity": "200", "unit": "g"},
            {"name": "salt"},
        ],
    )
    ada = join()
    shop = ada.post("/me/shops", SHOP).json()
    lines = [
        {"name": "milk", "packs": 2, "quantity": "1", "unit": "l", "price": "2.30"},
        {"name": "ice cream", "packs": 2, "frozen": True},
    ]

    kept = ada.post(RECEIPTS, {"shop_id": shop["id"], "day": day(1), "lines": lines})

    assert (kept.status_code, kept.json()) == (
        201,
        {"added": ["milk", "ice cream"], "priced": ["milk"]},
    )
    items = {item["name"]: item for item in ada.get("/me/pantry/items").json()["items"]}
    assert (items["milk"]["quantity"], items["milk"]["unit"]) == ("2", "l")
    assert (items["ice cream"]["quantity"], items["ice cream"]["frozen"]) == ("2", True)

    plate = ada.get(f"/me/shops/{shop['id']}/plates/milk-rice").json()
    assert (plate["servings"], plate["dish"], plate["plate"]) == (4, "0.46", "0.12")
    assert [food["name"] for food in plate["foods"]] == ["milk"]
    assert [food["name"] for food in plate["missing"]] == ["rice"]
    assert plate["staples"] == ["salt"]
    # Twice the people: twice the dish, and the same plate.
    double = ada.get(f"/me/shops/{shop['id']}/plates/milk-rice?servings=8").json()
    assert (double["dish"], double["plate"]) == ("0.92", "0.12")


def test_a_receipt_replaces_older_prices_only(join: Join) -> None:
    ada = join()
    shop = ada.post("/me/shops", SHOP).json()
    estimate = f"/me/shops/{shop['id']}/prices"
    by_hand = {"food": "milk", "price": "9", "quantity": "1", "unit": "l"}
    ada.post(estimate, {"prices": [by_hand]})
    line = {"name": "milk", "quantity": "1", "unit": "l", "price": "1.15"}

    old = ada.post(RECEIPTS, {"shop_id": shop["id"], "day": day(30), "lines": [line]}).json()
    new = ada.post(RECEIPTS, {"shop_id": shop["id"], "day": day(), "lines": [line]}).json()

    assert (old["priced"], new["priced"]) == ([], ["milk"])


def test_wrong_receipts_change_nothing(join: Join) -> None:
    ada, eve = join("ada"), join("eve")
    shop = eve.post("/me/shops", SHOP).json()
    line = {"name": "milk", "price": "1"}

    assert ada.post(RECEIPTS, {"shop_id": shop["id"], "lines": [line]}).status_code == 404
    for body in (
        {"lines": []},
        {"lines": [line | {"unit": "l"}]},
        {"lines": [line | {"price": "-1"}]},
        {"lines": [line], "day": day(900)},
        {"lines": [line], "day": day(-5)},
    ):
        assert error_code(ada.post(RECEIPTS, body)) == "invalid_request", body
    assert ada.get("/me/pantry/items").json()["items"] == []


def test_a_program_reads_the_receipt_itself(
    join: Join, browser: Browser, add_recipe: AddRecipe
) -> None:
    add_recipe(title="Milk rice", ingredients=[{"name": "milk", "quantity": "1", "unit": "l"}])
    ada = join()
    shop = ada.post("/me/shops", SHOP).json()
    line = {"name": "milk", "quantity": "1", "unit": "l", "price": "1.15"}
    body = {"shop_id": shop["id"], "lines": [line]}
    plate = f"/me/shops/{shop['id']}/plates/milk-rice"

    assert call(browser, create(ada, HOUSEHOLD), RECEIPTS, body).status_code == 403
    assert call(browser, create(ada, FILL), RECEIPTS, body).json()["priced"] == ["milk"]
    assert call(browser, create(ada, HOUSEHOLD), plate).json()["dish"] == "1.15"
    assert ada.get(f"/me/shops/{shop['id']}/plates/nothing").status_code == 404
