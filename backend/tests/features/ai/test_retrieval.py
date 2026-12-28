"""F09, first part: find the recipes that can answer a question."""

from typing import Any

import pytest
from sqlalchemy.orm import Session

from app.ai.evaluation.search_quality import evaluate_search
from app.ai.retrieval.indexing import embed_recipes
from app.ai.retrieval.search import Limits, search
from app.infrastructure.embeddings import EmbeddingsUnavailableError, FakeEmbedder
from app.infrastructure.orm import SessionFactory
from app.modules.catalog.foods import FoodGroup
from app.modules.catalog.matching import LeftOut
from app.modules.catalog.models import Recipe
from app.modules.catalog.publication import retract
from app.modules.studio.content import DraftContent
from app.modules.studio.service import create_draft, submit
from tests.features.catalog.recipes import AddRecipe
from tests.features.mailbox import Mailbox
from tests.features.studio.conftest import CONTENT


@pytest.fixture(autouse=True)
def cookbook(add_recipe: AddRecipe, mailbox: Mailbox) -> dict[str, Recipe]:
    soup = [{"name": "red lentils"}, {"name": "milk"}]
    recipes = {
        "tagine": add_recipe(),
        "soup": add_recipe(title="Lentil soup", description="For cold days.", ingredients=soup),
    }
    mailbox.deliver()
    return recipes


def titles(db: Session, question: str, **limits: Any) -> list[str]:  # noqa: ANN401
    db.rollback()
    found = search(db, FakeEmbedder(), question, Limits(**limits))
    return [db.get_one(Recipe, one.recipe_id).slug for one in found]


def test_the_best_answer_of_both_searches_comes_first(db: Session) -> None:
    assert titles(db, "a soup with lentils, please")[0] == "lentil-soup"
    assert titles(db, "chicken and preserved lemon")[0] == "chicken-tagine"


def test_what_is_left_out_is_never_found(db: Session) -> None:
    without_milk = LeftOut(groups=frozenset({FoodGroup.MILK}))

    assert "lentil-soup" not in titles(db, "lentil soup", left_out=without_milk)
    assert titles(db, "lentil soup", max_time=30) == []


def test_a_hidden_recipe_disappears_at_once(db: Session, cookbook: dict[str, Recipe]) -> None:
    retract(db, db.merge(cookbook["soup"]))
    db.commit()

    assert "lentil-soup" not in titles(db, "lentil soup")


def test_the_words_still_answer_when_the_model_does_not(
    db: Session, monkeypatch: pytest.MonkeyPatch
) -> None:
    def fail(*_: object) -> None:
        raise EmbeddingsUnavailableError("down")

    monkeypatch.setattr(FakeEmbedder, "embed_question", fail)

    assert titles(db, "lentil soup") == ["lentil-soup"]
    assert [one.distance for one in search(db, None, "lentil soup", Limits())] == [None]


def test_a_question_of_symbols_finds_nothing_by_words(db: Session) -> None:
    for question in ("", "\0", "!!! & | ( '", "the of and"):
        assert search(db, None, question, Limits()) == []


def test_vectors_are_computed_once_and_follow_the_published_version(
    db: Session,
    add_recipe: AddRecipe,
    mailbox: Mailbox,
    scalar: Any,  # noqa: ANN401
) -> None:
    count = "SELECT count(*) FROM retrieval_chunks"
    assert scalar(count) == 6
    assert embed_recipes(db, FakeEmbedder()) == 0

    add_recipe(title="Draft", published=False)
    mailbox.deliver()

    assert scalar(count) == 6


def test_a_question_about_something_else_finds_nothing(
    db: Session, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(FakeEmbedder, "farthest", 0.3)

    assert titles(db, "my days with a bicycle") == []


def test_the_evaluation_leaves_no_trace(
    factory: SessionFactory,
    db: Session,
    scalar: Any,  # noqa: ANN401
) -> None:
    submit(db, create_draft(db, None, DraftContent.model_validate(CONTENT)))
    db.commit()
    questions = [
        {"kind": "dish", "question": "lentil soup", "answers": ["Lentil soup"]},
        {"kind": "dish", "question": "this week", "answers": ["Lentils of the week"]},
        {"kind": "dish", "question": "pie", "answers": ["Absent"]},
        {"kind": "nothing", "question": "zzz", "answers": []},
    ]

    report = evaluate_search(factory, None, questions)

    assert "3 asked, 1 skipped. Recipes: 3" in report
    assert "dish: 2 of 2 found, recall@5 100%, MRR 1.00" in report
    assert "nothing: 1 of 1 without a result" in report
    assert scalar("SELECT count(*) FROM recipes WHERE published_version_id IS NOT NULL") == 2
