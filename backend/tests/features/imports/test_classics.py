"""The classics of each country: free pages, and recipes written for this site."""

import json
from pathlib import Path

import pytest
from sqlalchemy.orm import Session

from app.modules.accounts.models import Role
from app.modules.catalog.models import Origin
from app.modules.imports import classics
from tests.features.browser import Browser
from tests.features.catalog.recipes import AddRecipe
from tests.features.imports.fake_library import SOUP
from tests.features.mailbox import Mailbox
from tests.features.people import Join


def _dish(title: str, **more: object) -> dict[str, object]:
    return {
        "title": title,
        "wikipedia": f"{title} (dish)",
        "description": "A dish of the valley, slow and warm.",
        "servings": 4,
        "prep_minutes": 20,
        "cook_minutes": 40,
        "countries": ["NG"],
        "ingredients": [
            {"name": "yam", "ingredient": "Yam", "quantity": "0.5", "unit": "kg"},
            {"name": "oil", "quantity": "2", "quantity_max": "3", "unit": "tbsp"},
            {"name": "salt", "text": "Salt, to taste"},
        ],
        "steps": [{"instruction": "Boil the yam with salt.", "duration_seconds": 1200}],
    } | more


@pytest.fixture(autouse=True)
def folder(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    nigeria = {
        "country": "NG",
        "imports": ["Cookbook:Lentil Soup"],
        "recipes": [_dish("Yam pottage"), _dish("Yam fries")],
    }
    ghana = {"country": "GH", "imports": [], "recipes": [_dish("Ampesi", countries=["GH"])]}
    for country in (nigeria, ghana):
        path = tmp_path / f"{country['country']}.json"
        path.write_text(json.dumps(country), encoding="utf-8")
    monkeypatch.setattr(classics, "FOLDER", tmp_path)
    return tmp_path


@pytest.fixture
def chief(join: Join) -> Browser:
    return join("chief", Role.ADMINISTRATOR)


def _waiting(chief: Browser) -> dict[str, str]:
    return {item["title"]: item["origin"] for item in chief.get("/admin/reviews").json()["items"]}


def test_the_classics_wait_for_approval(
    chief: Browser, browser: Browser, mailbox: Mailbox, db: Session
) -> None:
    mailbox.library.pages["Cookbook:Lentil Soup"] = SOUP
    mailbox.library.articles = {"Yam pottage (dish)": "Yam pottage.jpg"}

    assert classics.request_classics(db, ["NG"]) == 2
    db.commit()
    mailbox.deliver()
    mailbox.deliver()

    assert _waiting(chief) == {"Yam pottage": "ai", "Yam fries": "ai", "Lentil Soup": "imported"}
    assert browser.get("/recipes").json()["items"] == []
    items = chief.get("/admin/reviews").json()["items"]
    recipes = {
        item["title"]: chief.get(f"/admin/reviews/{item['id']}").json()["recipe"] for item in items
    }
    # A dish without a sure photo has none.
    assert recipes["Yam fries"]["photo"] is None
    photo = recipes["Yam pottage"]["photo"]
    assert (photo["attribution"], photo["alt_text"]) == ("Ana & Co", "Yam pottage")
    assert recipes["Yam pottage"]["ingredients"][2]["note"] == "to taste"
    assert recipes["Yam pottage"]["ingredients"][1]["quantity_max"] == "3"


def test_a_general_article_gives_no_photo(
    chief: Browser, mailbox: Mailbox, db: Session, folder: Path
) -> None:
    ghana = {"country": "GH", "imports": [], "recipes": [_dish("Ampesi", pictured=False)]}
    (folder / "GH.json").write_text(json.dumps(ghana), encoding="utf-8")
    mailbox.library.articles = {"Ampesi (dish)": "Market.jpg"}

    classics.request_classics(db, ["GH"])
    db.commit()
    mailbox.deliver()

    [item] = chief.get("/admin/reviews").json()["items"]
    assert (item["title"], item["card"]["photo"]) == ("Ampesi", None)


def test_asking_twice_adds_nothing(chief: Browser, mailbox: Mailbox, db: Session) -> None:
    for _ in range(2):
        classics.request_classics(db, None)
        db.commit()
        mailbox.deliver()

    assert sorted(_waiting(chief)) == ["Ampesi", "Yam fries", "Yam pottage"]


def test_a_dish_loaded_before_learns_its_course(
    chief: Browser, mailbox: Mailbox, db: Session, folder: Path
) -> None:
    for course in (None, "side"):
        ghana = {"country": "GH", "imports": [], "recipes": [_dish("Ampesi", course=course)]}
        (folder / "GH.json").write_text(json.dumps(ghana), encoding="utf-8")
        classics.request_classics(db, ["GH"])
        db.commit()
        mailbox.deliver()

    [item] = chief.get("/admin/reviews").json()["items"]
    assert item["card"]["course"] == "side"


def test_a_long_run_goes_on_later(
    chief: Browser, mailbox: Mailbox, db: Session, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(classics, "LONGEST_RUN_SECONDS", 0.0)
    classics.request_classics(db, None)
    db.commit()

    mailbox.deliver()

    assert len(_waiting(chief)) == 3


def test_a_site_that_is_down_loses_nothing(chief: Browser, mailbox: Mailbox, db: Session) -> None:
    mailbox.library.broken = True
    classics.request_classics(db, ["GH"])
    db.commit()
    mailbox.deliver()
    assert _waiting(chief) == {}

    mailbox.library.broken = False
    classics.request_classics(db, ["GH"])
    db.commit()
    mailbox.deliver()
    assert list(_waiting(chief)) == ["Ampesi"]


def test_an_unknown_country_is_refused(db: Session) -> None:
    with pytest.raises(LookupError):
        classics.request_classics(db, ["FR"])


def test_the_samples_get_their_photo(
    browser: Browser, mailbox: Mailbox, db: Session, add_recipe: AddRecipe
) -> None:
    add_recipe(origin=Origin.AI, title="Ratatouille")
    add_recipe(origin=Origin.AI, title="Unknown dish")
    mailbox.library.articles = {"Ratatouille": "Ratatouille.jpg"}

    assert classics.request_sample_photos(db) == 1
    db.commit()
    mailbox.deliver()

    photo = browser.get("/recipes/ratatouille").json()["photo"]
    assert (photo["attribution"], photo["license"]) == ("Ana & Co", "CC BY 2.0")
    assert browser.get("/recipes/unknown-dish").json()["photo"] is None
    assert classics.request_sample_photos(db) == 0
