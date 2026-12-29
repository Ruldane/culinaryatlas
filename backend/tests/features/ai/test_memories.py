"""F40: find the dish of a memory, by questions."""

from typing import Any

import pytest

from app.ai.providers.base import ModelError
from tests.features.ai.conversation import Scripted
from tests.features.browser import Browser, error_code
from tests.features.catalog.recipes import AddRecipe
from tests.features.mailbox import Mailbox
from tests.features.people import Join

PATH = "/assistant/memories"
MEMORY = "My aunt in Fez lifted a clay lid and it smelled of lemon and chicken."


def case(**changes: Any) -> dict[str, Any]:  # noqa: ANN401
    guess = {
        "name": "Tajine",
        "country": "MA",
        "why": "The clay lid and the lemon.",
        "confidence": "possible",
        "recipe": "chicken-tagine",
    }
    return {
        "message": "I see a clay pot.",
        "questions": ["Was it eaten with bread?", "Were there olives?"],
        "guesses": [guess],
    } | changes


def look(person: Browser, asked: Any, mailbox: Mailbox) -> Any:  # noqa: ANN401
    assert asked.status_code == 202, asked.text
    mailbox.deliver()
    return person.get(f"{PATH}/{asked.json()['id']}").json()


def test_a_memory_leads_to_questions_then_to_a_dish(
    join: Join, mailbox: Mailbox, add_recipe: AddRecipe
) -> None:
    add_recipe()
    ada = join()
    strong = case(questions=[], guesses=[case()["guesses"][0] | {"confidence": "strong"}])
    mailbox.model = model = Scripted(case(), strong)

    first = look(ada, ada.post(PATH, {"memory": MEMORY}), mailbox)
    second = look(ada, ada.post(f"{PATH}/{first['id']}/answers", {"answers": ["Yes", ""]}), mailbox)

    assert first["round"] == 1
    assert first["answer"]["questions"] == case()["questions"]
    assert model.asked[0][1]["recipes"][0]["id"] == "chicken-tagine"
    assert second["round"] == 2
    # A question without an answer is no clue.
    assert second["clues"] == [{"question": "Was it eaten with bread?", "answer": "Yes"}]
    (guess,) = second["answer"]["guesses"]
    assert (guess["confidence"], guess["recipe"]["slug"]) == ("strong", "chicken-tagine")


def test_a_recipe_or_a_country_that_does_not_exist_is_dropped(
    join: Join, mailbox: Mailbox, add_recipe: AddRecipe
) -> None:
    add_recipe()
    ada = join()
    invented = case()["guesses"][0] | {"recipe": "invented", "country": "XX"}
    mailbox.model = Scripted(case(guesses=[invented]))

    (guess,) = look(ada, ada.post(PATH, {"memory": MEMORY}), mailbox)["answer"]["guesses"]

    assert (guess["name"], guess["recipe"], guess["country"]) == ("Tajine", None, None)


def test_the_last_round_must_give_a_guess(join: Join, mailbox: Mailbox) -> None:
    ada = join()
    more = case(guesses=[])
    mailbox.model = model = Scripted(more, more, more, more, case(questions=[]))
    said = look(ada, ada.post(PATH, {"memory": MEMORY}), mailbox)
    for _ in range(3):
        asked = ada.post(f"{PATH}/{said['id']}/answers", {"answers": ["Yes", "No"]})
        said = look(ada, asked, mailbox)

    assert [data["last_round"] for _, data in model.asked] == [False, False, False, True, True]
    assert model.asked[-1][1]["problems"] == [
        "no more question can be asked",
        "give your best guess now, even a faint one",
    ]
    assert (said["round"], said["answer"]["questions"]) == (4, [])
    again = ada.post(f"{PATH}/{said['id']}/answers", {"answers": ["Yes"]})
    assert (again.status_code, error_code(again)) == (409, "case_closed")


def test_a_link_from_the_model_is_never_shown(join: Join, mailbox: Mailbox) -> None:
    ada = join()
    mailbox.model = Scripted(*[case(message="See https://example.com")] * 2)

    answer = look(ada, ada.post(PATH, {"memory": MEMORY}), mailbox)

    assert (answer["status"], answer["error"], answer["answer"]) == ("failed", "no_lead", None)


def test_a_failed_model_is_told(join: Join, mailbox: Mailbox) -> None:
    ada = join()
    mailbox.model = Scripted(ModelError("model_unavailable"))

    answer = look(ada, ada.post(PATH, {"memory": MEMORY}), mailbox)

    assert (answer["status"], answer["error"]) == ("failed", "model_unavailable")


def test_a_memory_is_private(join: Join, mailbox: Mailbox) -> None:
    ada, eve = join("ada"), join("eve")
    mine = look(ada, ada.post(PATH, {"memory": MEMORY}), mailbox)

    assert eve.get(f"{PATH}/{mine['id']}").status_code == 404
    assert eve.post(f"{PATH}/{mine['id']}/answers", {"answers": ["x"]}).status_code == 404


@pytest.mark.parametrize("answers", [[], [""], ["", ""], ["a"], ["a", "b", "c"]])
def test_the_answers_fit_the_questions(answers: list[str], join: Join, mailbox: Mailbox) -> None:
    ada = join()
    mailbox.model = Scripted(case())
    first = look(ada, ada.post(PATH, {"memory": MEMORY}), mailbox)

    assert ada.post(f"{PATH}/{first['id']}/answers", {"answers": answers}).status_code == 422


def test_a_memory_too_short_or_without_an_account_is_refused(join: Join, browser: Browser) -> None:
    assert join().post(PATH, {"memory": "A cake"}).status_code == 422
    assert browser.get(f"{PATH}/0198c0de-0000-7000-8000-000000000001").status_code == 401


def test_a_memory_is_not_a_kitchen_help(join: Join) -> None:
    ada = join()
    mine = ada.post(PATH, {"memory": MEMORY}).json()

    assert ada.get(f"/assistant/kitchen-help/{mine['id']}").status_code == 404
    assert ada.post(f"/assistant/kitchen-help/{mine['id']}/save").status_code == 404
