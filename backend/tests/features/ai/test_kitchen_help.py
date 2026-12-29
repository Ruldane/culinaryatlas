"""F34 to F36: read a family card, listen to a recipe, save a dish."""

from collections.abc import Callable
from typing import Any

import pytest
from sqlalchemy import text
from sqlalchemy.orm import Session, sessionmaker

from app.ai.kitchen.service import purge_requests
from app.ai.kitchen.tasks import is_spoiled
from app.ai.providers.base import ModelError
from app.ai.providers.fake import FakeModel
from app.core.config import Settings
from app.infrastructure.storage import FileStore
from tests.features.ai.conversation import Scripted
from tests.features.browser import Browser, error_code
from tests.features.catalog.recipes import AddRecipe
from tests.features.mailbox import Mailbox
from tests.features.people import Join
from tests.features.pictures import picture

HELP = "/assistant/kitchen-help"
STORY = "My aunt's potato cake. You take a kilo of potatoes and butter, and you bake it."


def kept(**changes: Any) -> dict[str, Any]:  # noqa: ANN401
    return FakeModel()._kept("Potato cake", "") | changes


def plan(**changes: Any) -> dict[str, Any]:  # noqa: ANN401
    return FakeModel()._rescue({"problem": "too salty"}) | changes


def trouble(person: Browser, problem: str = "Far too salty", **changes: Any) -> Any:  # noqa: ANN401
    body = {"slug": "chicken-tagine", "step": 2, "problem": problem} | changes
    return person.post("/assistant/rescues", body)


def read(person: Browser, asked: Any, mailbox: Mailbox) -> Any:  # noqa: ANN401
    assert asked.status_code == 202, asked.text
    mailbox.deliver()
    return person.get(f"{HELP}/{asked.json()['id']}").json()


def test_a_card_becomes_a_private_draft(
    join: Join, mailbox: Mailbox, feature_settings: Settings, scalar: Callable[..., Any]
) -> None:
    ada = join()
    asked = ada.request("POST", "/assistant/family-recipes", content=picture())
    key = f"cards/{asked.json()['id']}"
    assert FileStore(feature_settings).get(key)

    answer = read(ada, asked, mailbox)

    assert FileStore(feature_settings).get(key) is None
    assert answer["kept"]["original"] == "Pommes de terre, 1 kg. Beurre."
    assert answer["kept"]["doubts"] == ["The heat of the oven is not written."]
    # What the card does not say stays empty.
    assert answer["kept"]["recipe"]["servings"] is None
    assert scalar("SELECT count(*) FROM recipe_drafts") == 0

    first = ada.post(f"{HELP}/{answer['id']}/save").json()
    again = ada.post(f"{HELP}/{answer['id']}/save").json()

    assert first == again
    draft = ada.get(f"/studio/recipes/{first['recipe_id']}").json()
    assert draft["content"]["title"] == "Grandma's potato cake"
    assert (draft["status"], draft["origin"]) == ("editing", "user")


def test_a_told_recipe_is_put_in_order(join: Join, mailbox: Mailbox) -> None:
    ada = join()
    mailbox.model = model = Scripted(kept())

    answer = read(ada, ada.post("/assistant/told-recipes", {"story": STORY}), mailbox)

    assert model.asked == [("listen", {"story": STORY})]
    assert answer["kept"]["original"] == STORY
    assert answer["kept"]["recipe"]["steps"][0]["duration_seconds"] == 2400


def test_words_without_a_recipe_are_told(join: Join, mailbox: Mailbox) -> None:
    ada = join()
    mailbox.model = Scripted(kept(ingredients=[], steps=[]))

    answer = read(ada, ada.post("/assistant/told-recipes", {"story": STORY}), mailbox)

    assert (answer["status"], answer["error"]) == ("failed", "no_recipe")
    assert error_code(ada.post(f"{HELP}/{answer['id']}/save")) == "nothing_to_save"


def test_a_dish_is_saved_at_its_step(join: Join, mailbox: Mailbox, add_recipe: AddRecipe) -> None:
    add_recipe()
    ada = join()
    mailbox.model = model = Scripted(plan())

    answer = read(ada, trouble(ada), mailbox)

    ((task, data),) = model.asked
    assert (task, data["step"], data["problem"]) == ("rescue", 2, "Far too salty")
    assert data["recipe"]["title"] == "Chicken tagine"
    assert answer["rescue"]["now"][0] == "Take the pan off the heat."
    # The warning about poultry comes from the site.
    assert "poultry" in answer["rescue"]["notes"]


@pytest.mark.parametrize(
    "problem",
    [
        "The chicken smells bad",
        "I left it on the table overnight",
        "Il y a du moisi dessus",
        "The stew stood for 6 hours in the kitchen",
    ],
)
def test_spoiled_food_never_reaches_the_model(
    join: Join, mailbox: Mailbox, add_recipe: AddRecipe, problem: str
) -> None:
    add_recipe()
    ada = join()
    mailbox.model = model = Scripted()

    answer = read(ada, trouble(ada, problem), mailbox)

    assert answer["rescue"]["throw_away"]
    assert model.asked == []


@pytest.mark.parametrize("problem", ["The sauce split", "It is burnt", "Too spicy for the kids"])
def test_an_ordinary_accident_is_not_spoiled_food(problem: str) -> None:
    assert not is_spoiled(problem)


def test_a_rescue_never_uses_what_the_person_leaves_out(
    join: Join, mailbox: Mailbox, add_recipe: AddRecipe
) -> None:
    add_recipe()
    ada = join()
    ada.patch("/me/preferences", {"excluded_groups": ["milk"]})
    creamy = plan(now=["Stir in 100 ml of cream."])
    mailbox.model = model = Scripted(creamy, plan(), creamy, creamy)

    corrected = read(ada, trouble(ada), mailbox)
    refused = read(ada, trouble(ada), mailbox)

    assert corrected["status"] == "succeeded"
    assert "milk must be left out" in model.asked[1][1]["problems"][0]
    assert refused["error"] == "recipe_refused"


def test_a_failure_is_told_and_never_paid_twice(
    join: Join, mailbox: Mailbox, add_recipe: AddRecipe, db: Session
) -> None:
    add_recipe()
    ada = join()
    mailbox.model = Scripted(ModelError("model_unavailable"))
    assert read(ada, trouble(ada), mailbox)["error"] == "model_unavailable"

    asked = trouble(ada)
    db.execute(text("UPDATE kitchen_requests SET status = 'running' WHERE status = 'queued'"))
    db.commit()
    mailbox.model = model = Scripted()

    assert read(ada, asked, mailbox)["error"] == "interrupted"
    assert model.asked == []


def test_requests_are_private_and_checked(
    join: Join, browser: Browser, add_recipe: AddRecipe
) -> None:
    add_recipe()
    ada, bob = join(), join("bob")
    asked = trouble(ada).json()

    assert bob.get(f"{HELP}/{asked['id']}").status_code == 404
    assert bob.post(f"{HELP}/{asked['id']}/save").status_code == 404
    assert trouble(ada, step=9).status_code == 404
    assert trouble(ada, slug="nothing").status_code == 404
    assert ada.post("/assistant/told-recipes", {"story": "Soup"}).status_code == 422
    assert trouble(browser).status_code == 401


def test_requests_are_forgotten_after_a_week(
    join: Join,
    db: Session,
    factory: sessionmaker[Session],
    feature_settings: Settings,
    scalar: Callable[..., Any],
) -> None:
    ada = join()
    old = ada.request("POST", "/assistant/family-recipes", content=picture()).json()
    ada.post("/assistant/told-recipes", {"story": STORY})
    db.execute(
        text("UPDATE kitchen_requests SET created_at = now() - interval '8 days' WHERE id = :id"),
        {"id": old["id"]},
    )
    db.commit()
    store = FileStore(feature_settings)

    with factory.begin() as session:
        purge_requests(session, store)

    assert store.get(f"cards/{old['id']}") is None
    assert scalar("SELECT count(*) FROM kitchen_requests") == 1
