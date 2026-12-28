"""F23: a recipe in another language, checked line by line."""

from collections.abc import Callable
from typing import Any

import pytest

from app.ai.providers.base import ModelError
from tests.features.ai.conversation import Scripted
from tests.features.browser import Browser, error_code
from tests.features.catalog.recipes import AddRecipe
from tests.features.mailbox import Mailbox
from tests.features.people import Join

FRENCH = "/recipes/chicken-tagine/translations/fr"


def in_french(**changes: Any) -> dict[str, Any]:  # noqa: ANN401
    return {
        "title": "Tajine de poulet",
        "description": "Cuit doucement au citron confit.",
        "ingredients": [
            {"name": "hauts de cuisse de poulet", "note": "", "section": ""},
            {"name": "citron confit", "note": "", "section": ""},
            {"name": "Sel, selon le goût", "note": "", "section": ""},
        ],
        "steps": ["Faites dorer le poulet.", "Couvrez et laissez mijoter."],
    } | changes


def test_a_translation_is_made_once_and_open_to_everyone(
    join: Join, browser: Browser, mailbox: Mailbox, add_recipe: AddRecipe
) -> None:
    add_recipe()
    ada = join()
    assert browser.get(FRENCH).json() == {
        "status": "none",
        "error": None,
        "content": None,
        "may_ask": False,
    }
    assert ada.get(FRENCH).json()["may_ask"]

    assert ada.post(FRENCH).json()["status"] == "queued"
    assert ada.post(FRENCH).json()["status"] == "queued"
    model = mailbox.model = Scripted(in_french())
    mailbox.deliver()

    read = browser.get(FRENCH).json()
    assert (read["status"], read["content"]) == ("succeeded", in_french())
    ((task, data),) = model.asked
    assert (task, data["language"], data["title"]) == ("translate", "French", "Chicken tagine")
    # A line without a quantity is sent whole, because it is shown whole.
    assert data["ingredients"][2] == {"name": "Salt, to taste", "note": "", "section": ""}
    # The recipe itself did not change.
    assert browser.get("/recipes/chicken-tagine").json()["title"] == "Chicken tagine"
    assert ada.post(FRENCH).json()["status"] == "succeeded"


@pytest.mark.parametrize(
    "wrong",
    [
        {"steps": ["Faites dorer le poulet."]},
        {"steps": ["Faites dorer le poulet.", ""]},
        {"steps": ["Faites dorer le poulet.", "Mijotez 60 minutes."]},
        {"title": "Tajine, voir www.example.com"},
        {"description": "Cuit doucement. " * 20},
    ],
)
def test_a_translation_that_is_not_faithful_is_refused(
    join: Join, mailbox: Mailbox, add_recipe: AddRecipe, wrong: dict[str, Any]
) -> None:
    add_recipe()
    ada = join()
    ada.post(FRENCH)
    mailbox.model = Scripted(in_french(**wrong))

    mailbox.deliver()

    read = ada.get(FRENCH).json()
    assert (read["status"], read["error"], read["content"]) == ("failed", "not_faithful", None)


def test_numbers_may_be_written_as_in_french(
    join: Join, mailbox: Mailbox, add_recipe: AddRecipe
) -> None:
    steps = ["Bake at 350 °F for 1.5 hours.", "Rest ½ hour."]
    add_recipe(steps=[{"instruction": step} for step in steps])
    ada = join()
    ada.post(FRENCH)
    french = ["Enfournez à 350 °F pendant 1,5 heure.", "Laissez reposer ½ heure."]
    mailbox.model = Scripted(in_french(steps=french))

    mailbox.deliver()

    assert ada.get(FRENCH).json()["content"]["steps"] == french


def test_a_failed_translation_can_be_asked_again(
    join: Join, mailbox: Mailbox, add_recipe: AddRecipe, scalar: Callable[..., Any]
) -> None:
    add_recipe()
    ada = join()
    ada.post(FRENCH)
    mailbox.model = Scripted(ModelError("model_unavailable"), in_french())
    mailbox.deliver()
    assert ada.get(FRENCH).json()["error"] == "model_unavailable"

    ada.post(FRENCH)
    mailbox.deliver()

    assert ada.get(FRENCH).json()["status"] == "succeeded"
    assert scalar("SELECT count(*) FROM ai_calls WHERE task = 'translate'") == 2


def test_what_cannot_be_translated(
    join: Join, browser: Browser, mailbox: Mailbox, add_recipe: AddRecipe
) -> None:
    add_recipe()
    add_recipe(title="Hidden soup", published=False)
    ada = join()

    assert error_code(ada.post(FRENCH.replace("/fr", "/en"))) == "same_language"
    assert ada.post("/recipes/hidden-soup/translations/fr").status_code == 404
    assert ada.post(FRENCH.replace("/fr", "/de")).status_code == 422
    assert browser.post(FRENCH).status_code == 401
