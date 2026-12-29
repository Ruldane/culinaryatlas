"""What a recipe does not say is estimated by the AI, and the page says so."""

from typing import Any

import pytest
from sqlalchemy.orm import Session

from app.ai.providers.base import ModelError
from app.modules.accounts.models import Role
from app.modules.catalog.estimates import ask_for_all_estimates
from app.modules.catalog.models import Origin
from tests.features.ai.conversation import Scripted
from tests.features.browser import Browser
from tests.features.catalog.recipes import AddRecipe
from tests.features.imports.fake_library import SOUP
from tests.features.mailbox import Mailbox
from tests.features.people import Join

SILENT: dict[str, Any] = {
    "servings": None,
    "prep_minutes": None,
    "cook_minutes": None,
    "total_minutes": None,
    "difficulty": None,
    "course": None,
}
FACTS = {
    "servings": 6,
    "prep_minutes": 20,
    "cook_minutes": 90,
    "total_minutes": 110,
    "difficulty": "medium",
    "course": "main",
}
TAGINE = "/recipes/chicken-tagine"


def _estimate(db: Session, mailbox: Mailbox) -> int:
    count = ask_for_all_estimates(db)
    db.commit()
    mailbox.deliver()
    return count


def test_what_is_missing_is_estimated_and_marked(
    browser: Browser, mailbox: Mailbox, db: Session, add_recipe: AddRecipe
) -> None:
    add_recipe(**SILENT)
    model = mailbox.model = Scripted(FACTS)

    assert _estimate(db, mailbox) == 1

    recipe = browser.get(TAGINE).json()
    assert {name: recipe[name] for name in FACTS} == FACTS
    assert recipe["estimated"] == ["servings", "time", "difficulty", "course"]
    ((task, data),) = model.asked
    assert (task, data["title"]) == ("estimate", "Chicken tagine")
    assert data["steps"][1] == {"instruction": "Cover and simmer.", "minutes": 60.0}
    # A recipe that has everything is never sent again.
    assert _estimate(db, mailbox) == 0
    # The estimated time counts in the search.
    assert browser.get("/recipes", params={"max_time": 60}).json()["items"] == []


def test_what_the_recipe_says_does_not_change(
    browser: Browser, mailbox: Mailbox, db: Session, add_recipe: AddRecipe
) -> None:
    add_recipe(servings=None)
    mailbox.model = Scripted(FACTS)

    _estimate(db, mailbox)

    recipe = browser.get(TAGINE).json()
    assert (recipe["servings"], recipe["estimated"]) == (6, ["servings"])
    assert (recipe["total_minutes"], recipe["difficulty"]) == (80, "easy")


def test_the_total_is_never_shorter_than_its_parts(
    browser: Browser, mailbox: Mailbox, db: Session, add_recipe: AddRecipe
) -> None:
    add_recipe(**SILENT)
    mailbox.model = Scripted(FACTS | {"total_minutes": 5})

    _estimate(db, mailbox)

    assert browser.get(TAGINE).json()["total_minutes"] == 110


@pytest.mark.parametrize("model", [None, Scripted(ModelError("model_failed"))])
def test_without_an_answer_the_facts_stay_empty(
    browser: Browser, mailbox: Mailbox, db: Session, add_recipe: AddRecipe, model: Scripted | None
) -> None:
    add_recipe(**SILENT)
    mailbox.model = model

    _estimate(db, mailbox)

    recipe = browser.get(TAGINE).json()
    assert (recipe["servings"], recipe["total_minutes"], recipe["estimated"]) == (None, None, [])


def test_an_import_is_complete_when_the_administrator_reads_it(
    join: Join, mailbox: Mailbox, add_recipe: AddRecipe
) -> None:
    chief = join("chief", Role.ADMINISTRATOR)
    add_recipe(origin=Origin.AI)
    page = SOUP
    mailbox.library.pages["Cookbook:Lentil Soup"] = page
    chief.post("/admin/imports", {"country": "MA", "pages": ["Cookbook:Lentil Soup"]})
    mailbox.deliver()
    mailbox.deliver()

    [item] = chief.get("/admin/reviews").json()["items"]
    recipe = chief.get(f"/admin/reviews/{item['id']}").json()["recipe"]
    assert recipe["servings"]
    assert recipe["total_minutes"]
    assert recipe["difficulty"]
