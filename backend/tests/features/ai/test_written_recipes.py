"""F11 and F12: recipes written by the assistant."""

from collections.abc import Callable
from typing import Any

from app.ai.evaluation.assistant_quality import evaluate_assistant
from app.ai.providers.base import ModelError
from app.ai.providers.fake import FakeModel
from app.infrastructure.embeddings import FakeEmbedder
from app.infrastructure.orm import SessionFactory
from app.modules.accounts.models import Role
from tests.features.ai.conversation import Scripted, ask, understood, written
from tests.features.browser import error_code
from tests.features.catalog.recipes import AddRecipe
from tests.features.mailbox import Mailbox
from tests.features.people import Join
from tests.features.studio.conftest import approve, submit

SOURCE = {
    "title": "Cookbook:Soup",
    "url": "https://en.wikibooks.org/wiki/Cookbook:Soup",
    "attribution": "Wikibooks contributors",
    "license": "CC BY-SA 4.0",
    "license_url": "https://creativecommons.org/licenses/by-sa/4.0/",
    "retrieved_at": "2026-12-28T10:00:00Z",
}


def test_a_new_recipe_is_marked_and_stays_private(
    join: Join, mailbox: Mailbox, scalar: Callable[..., Any]
) -> None:
    ada = join()

    run = ask(ada, mailbox, "Invent a dish. I have carrots and eggs")

    answer = run["answer"]
    assert (answer["kind"], answer["written_by"]) == ("recipe", "ai")
    assert answer["recipe"]["origin"] == "ai"
    assert (answer["recipe"]["source"], answer["recipe"]["countries"]) == (None, [])
    assert answer["notes"] == ["eggs", "allergens"]
    assert scalar("SELECT count(*) FROM recipes") == 0


def test_a_saved_recipe_is_a_draft_that_an_administrator_still_reads(
    join: Join, mailbox: Mailbox
) -> None:
    ada, root = join("ada"), join("chef", Role.ADMINISTRATOR)
    run = ask(ada, mailbox, "Invent a dish. I have carrots")
    address = f"/assistant/runs/{run['id']}/save"

    saved = ada.post(address).json()
    again = ada.post(address).json()

    assert saved == again
    draft = ada.get(f"/studio/recipes/{saved['recipe_id']}").json()
    assert (draft["origin"], draft["status"], draft["slug"]) == ("ai", "editing", None)
    submit(ada, draft)
    assert approve(root, draft).status_code == 204
    (recipe,) = ada.get("/recipes").json()["items"]
    assert recipe["origin"] == "ai"


def test_a_recipe_with_a_forbidden_food_is_corrected_once(join: Join, mailbox: Mailbox) -> None:
    ada = join()
    ada.patch("/me/preferences", {"excluded_groups": ["milk"]})
    line = {"quantity": "20", "unit": "g", "name": "butter", "note": ""}
    model = mailbox.model = Scripted(
        understood(intent="create"), written(ingredients=[line]), written()
    )

    run = ask(ada, mailbox, "invent something")

    assert run["answer"]["kind"] == "recipe"
    assert model.asked[2][1]["problems"] == ["milk must be left out, but this line has it: butter"]


def test_a_forbidden_food_hidden_in_a_step_is_found(join: Join, mailbox: Mailbox) -> None:
    steps = [{"instruction": "Finish with cream.", "minutes": None}]
    bad = written(steps=steps, leaves_out_groups=["milk"])
    mailbox.model = Scripted(understood(intent="create"), bad, bad)

    answer = ask(join(), mailbox, "invent something without milk")["answer"]

    assert (answer["recipe"], answer["fallback"]) == (None, "recipe_refused")


def test_claims_links_and_broken_limits_are_refused(join: Join, mailbox: Mailbox) -> None:
    first = written(description="An authentic dish, see https://example.com", total_minutes=90)
    model = mailbox.model = Scripted(
        understood(intent="create", max_minutes=30, servings=4), first, ModelError("model_refused")
    )

    answer = ask(join(), mailbox, "invent a quick dish for 4")["answer"]

    assert model.asked[2][1]["problems"] == [
        "the text must not contain: authentic",
        "the text must not contain: a link",
        "the total time must be at most 30 minutes",
        "the recipe must be for 4 servings",
    ]
    assert answer["fallback"] == "model_refused"


def test_dangerous_techniques_are_declined(join: Join, mailbox: Mailbox) -> None:
    ada = join()
    mailbox.model = Scripted(
        understood(intent="create"),
        understood(intent="create"),
        written(title="Shelf-stable carrots"),
    )

    before = ask(ada, mailbox, "invent a recipe for home canning of green beans")["answer"]
    after = ask(ada, mailbox, "invent something with carrots")["answer"]

    assert (before["kind"], before["fallback"]) == ("declined", "unsafe_topic")
    assert (after["kind"], after["fallback"]) == ("declined", "unsafe_topic")


def test_an_adaptation_leaves_the_original_as_it_is(
    join: Join, mailbox: Mailbox, add_recipe: AddRecipe
) -> None:
    add_recipe(title="Soup", origin="imported", source=SOURCE)
    ada, root = join("ada"), join("chef", Role.ADMINISTRATOR)
    original = ada.get("/recipes/soup").json()

    run = ask(ada, mailbox, "use an air fryer", recipe="soup", servings=3)

    answer = run["answer"]
    assert (run["kind"], answer["recipe"]["servings"]) == ("adapt", 3)
    assert answer["recipe"]["adapted_from"] == {"slug": "soup", "title": "Soup"}
    assert answer["recipe"]["countries"] == original["countries"]
    assert answer["changes"]
    assert "appliance" in answer["notes"]
    draft = {"id": ada.post(f"/assistant/runs/{run['id']}/save").json()["recipe_id"]}
    submit(ada, draft)
    assert approve(root, draft).status_code == 204
    public = ada.get("/recipes/soup-adapted").json()
    assert public["adapted_from"]["slug"] == "soup"
    assert public["source"]["attribution"] == "Wikibooks contributors"
    assert "Adapted with AI" in public["source"]["changes"]
    assert ada.get("/recipes/soup").json() == original


def test_a_failed_adaptation_says_so(join: Join, mailbox: Mailbox, add_recipe: AddRecipe) -> None:
    add_recipe(title="Soup")
    mailbox.model = Scripted(ModelError("model_unavailable"))

    run = ask(join(), mailbox, "without salt", recipe="soup")

    assert (run["status"], run["error"], run["answer"]) == ("failed", "model_unavailable", None)


def test_a_hidden_recipe_cannot_be_adapted(join: Join, mailbox: Mailbox) -> None:
    response = join().post(
        "/assistant/runs",
        {"question": "without salt", "recipe": "absent"},
        headers={"Idempotency-Key": "0198c0de-0000-7000-8000-000000000001"},
    )

    assert error_code(response) == "not_found"


def test_an_answer_without_a_recipe_cannot_be_saved(join: Join, mailbox: Mailbox) -> None:
    ada = join()
    run = ask(ada, mailbox, "soup")

    assert error_code(ada.post(f"/assistant/runs/{run['id']}/save")) == "no_recipe"


def test_the_evaluation_judges_with_fixed_rules(
    factory: SessionFactory, add_recipe: AddRecipe, scalar: Callable[..., Any]
) -> None:
    add_recipe(title="Potato tortilla", ingredients=[{"name": "eggs"}])

    report = evaluate_assistant(factory, FakeEmbedder(), FakeModel())

    assert "of 17 pass. Cost: 0.00 dollars." in report
    assert "expected declined, got" in report
    assert "the recipe is not in this catalog" in report
    # A recipe that waits for its review is no fault of the assistant.
    assert "soupe à l'oignon gratinée [question]\n    the recipe is not in this catalog" in report
    assert scalar("SELECT count(*) FROM ai_calls") == 0
