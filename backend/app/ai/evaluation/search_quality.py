"""Measure the search: `python -m app.manage evaluate-search`.

The imported recipes that wait for approval take part too. They are published in a transaction
that is always undone, so no reader ever sees them.
"""

import json
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.retrieval.indexing import RECIPES_AT_ONCE, embed_recipes
from app.ai.retrieval.search import Found, Limits, search
from app.infrastructure.embeddings import Embedder
from app.infrastructure.orm import SessionFactory
from app.modules.catalog.models import Recipe, RecipeVersion
from app.modules.catalog.names import slugify
from app.modules.catalog.publication import publish
from app.modules.studio.models import RecipeDraft

QUESTIONS = Path(__file__).with_name("questions.json")
SHOWN = 5


@dataclass(frozen=True)
class Question:
    """A question, and the titles that answer it. Without any, the right answer is nothing."""

    kind: str
    question: str
    answers: list[str]


@dataclass(frozen=True)
class Answer:
    """What the search gave: whether each of the first results is right."""

    question: Question
    right: list[bool]
    expected: int
    first: Found | None

    @property
    def recall(self) -> float:
        """Share of the right recipes among the first ones."""
        return sum(self.right) / min(self.expected, SHOWN)

    @property
    def rank(self) -> float:
        """1 when the first result is right, 1/2 when it is the second, and so on."""
        return next((1 / place for place, right in enumerate(self.right, 1) if right), 0.0)


def evaluate_search(
    factory: SessionFactory, embedder: Embedder | None, items: list[dict[str, Any]] | None = None
) -> str:
    """Ask every question and return a report."""
    data = json.loads(QUESTIONS.read_text(encoding="utf-8"))
    questions = [Question(**item) for item in items or data["questions"]]
    with factory() as db:
        try:
            recipes = _publish_waiting(db)
            while embedder and embed_recipes(db, embedder) == RECIPES_AT_ONCE:
                pass
            answers = [answer for one in questions if (answer := _ask(db, embedder, one))]
        finally:
            db.rollback()
    skipped = len(questions) - len(answers)
    header = f"Questions v{data['version']}: {len(answers)} asked, {skipped} skipped"
    model = embedder.model if embedder else "words only"
    return "\n".join([f"{header}. Recipes: {recipes}. Model: {model}", *_report(answers)])


def _publish_waiting(db: Session) -> int:
    waiting = select(RecipeDraft).where(RecipeDraft.submitted_version_id.is_not(None))
    for draft in db.scalars(waiting).all():
        version = db.get_one(RecipeVersion, draft.submitted_version_id)
        publish(db, db.get_one(Recipe, draft.recipe_id), version)
    published = select(Recipe.id).where(Recipe.published_version_id.is_not(None))
    return len(db.scalars(published).all())


def _ask(db: Session, embedder: Embedder | None, question: Question) -> Answer | None:
    wanted = {slugify(title) for title in question.answers}
    known = set(db.scalars(select(Recipe.slug).where(Recipe.slug.in_(wanted))))
    if question.answers and not known:
        return None
    found = search(db, embedder, question.question, Limits(), SHOWN)
    slugs = [db.get_one(Recipe, one.recipe_id).slug for one in found]
    right = [slug in known for slug in slugs]
    return Answer(question, right, len(known), found[0] if found else None)


def _report(answers: list[Answer]) -> list[str]:
    groups: defaultdict[str, list[Answer]] = defaultdict(list)
    for answer in answers:
        groups[answer.question.kind].append(answer)
        if answer.expected:
            groups["all with an answer"].append(answer)
    lines = []
    for kind, group in groups.items():
        if kind == "nothing":
            silent = sum(answer.first is None for answer in group)
            lines.append(f"{kind}: {silent} of {len(group)} without a result")
            continue
        found = sum(any(answer.right) for answer in group)
        recall = sum(answer.recall for answer in group) / len(group)
        rank = sum(answer.rank for answer in group) / len(group)
        lines.append(
            f"{kind}: {found} of {len(group)} found, recall@{SHOWN} {recall:.0%}, MRR {rank:.2f}"
        )
    missed = [one.question.question for one in answers if one.expected and not any(one.right)]
    return lines + [f"  missed: {question}" for question in missed]
