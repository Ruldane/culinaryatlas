"""Hybrid search: the words of the question and its meaning, joined by rank."""

import logging
from collections import defaultdict
from dataclasses import dataclass, field
from uuid import UUID

from sqlalchemy import ColumnElement, Text, cast, func, select
from sqlalchemy.dialects.postgresql import TSQUERY
from sqlalchemy.orm import Session

from app.ai.retrieval.models import RetrievalChunk
from app.infrastructure.embeddings import Embedder, EmbeddingsUnavailableError
from app.infrastructure.vectors import Vector
from app.modules.catalog.matching import LeftOut, allows
from app.modules.catalog.models import Recipe, RecipeSearch, RecipeVersion
from app.modules.catalog.reading import is_public

logger = logging.getLogger(__name__)

# How many recipes each of the two searches proposes.
CANDIDATES = 30
# The usual constant of reciprocal rank fusion. It keeps one lucky first place from deciding.
FUSION = 60
# On the questions of the evaluation, the meaning alone beats an equal mix. The words keep a
# say because they are the only ones to know a rare name.
WORDS_WEIGHT = 0.2


@dataclass(frozen=True)
class Limits:
    """What a recipe must respect. No search result may set it aside."""

    left_out: LeftOut = field(default_factory=LeftOut)
    max_time: int | None = None

    def conditions(self) -> list[ColumnElement[bool]]:
        """Return the same conditions for both searches."""
        rules = [is_public(), allows(self.left_out)]
        if self.max_time:
            # An unknown time is null, and null never passes this comparison.
            rules.append(RecipeVersion.total_minutes <= self.max_time)
        return rules


@dataclass(frozen=True)
class Found:
    """One recipe, and why it was found."""

    recipe_id: UUID
    score: float
    # Share of the words, and distance of the meaning: 0 is the same, 1 is unrelated.
    words: float | None
    distance: float | None


def search_by_meaning(
    db: Session, embedder: Embedder, question: str, limits: Limits
) -> list[tuple[UUID, float]]:
    """Return the closest recipes. Each one counts by its closest part."""
    vector = embedder.embed_question(question)
    distance = func.min(RetrievalChunk.embedding.bool_op("<=>")(cast(vector, Vector())))
    query = (
        select(Recipe.id, distance)
        .join(RecipeVersion, RecipeVersion.id == Recipe.published_version_id)
        .join(RecipeSearch, RecipeSearch.recipe_id == Recipe.id)
        .join(RetrievalChunk, RetrievalChunk.version_id == RecipeVersion.id)
        .where(RetrievalChunk.model == embedder.model, *limits.conditions())
        .group_by(Recipe.id)
        .order_by(distance, Recipe.id)
        .limit(CANDIDATES)
    )
    return [(recipe_id, float(value)) for recipe_id, value in db.execute(query)]


def search_by_words(db: Session, question: str, limits: Limits) -> list[tuple[UUID, float]]:
    """Return the recipes that share words with the question, the rarest matches first."""
    all_words = cast(func.plainto_tsquery("culinary", question), Text)
    any_word = cast(func.replace(all_words, "&", "|"), TSQUERY)
    rank = func.ts_rank(RecipeSearch.document, any_word)
    query = (
        select(Recipe.id, rank)
        .join(RecipeVersion, RecipeVersion.id == Recipe.published_version_id)
        .join(RecipeSearch, RecipeSearch.recipe_id == Recipe.id)
        .where(RecipeSearch.document.bool_op("@@")(any_word), *limits.conditions())
        .order_by(rank.desc(), Recipe.id)
        .limit(CANDIDATES)
    )
    return [(recipe_id, float(value)) for recipe_id, value in db.execute(query)]


def search(
    db: Session, embedder: Embedder | None, question: str, limits: Limits, limit: int = 8
) -> list[Found]:
    """Return the best recipes of both searches. Without the model, the words still answer."""
    question = question.replace("\0", "")
    by_words = search_by_words(db, question, limits)
    by_meaning: list[tuple[UUID, float]] = []
    if embedder:
        try:
            by_meaning = search_by_meaning(db, embedder, question, limits)
            if by_meaning and by_meaning[0][1] > embedder.farthest:
                return []
        except EmbeddingsUnavailableError:
            logger.warning("The embedding model does not answer: search by words only")
    return fuse(by_words, by_meaning)[:limit]


def fuse(by_words: list[tuple[UUID, float]], by_meaning: list[tuple[UUID, float]]) -> list[Found]:
    """Add the places of a recipe in the two lists: first in both beats first in one."""
    scores: defaultdict[UUID, float] = defaultdict(float)
    for ranking, weight in ((by_words, WORDS_WEIGHT), (by_meaning, 1.0)):
        for place, (recipe_id, _) in enumerate(ranking, start=1):
            scores[recipe_id] += weight / (FUSION + place)
    words, distances = dict(by_words), dict(by_meaning)
    found = [
        Found(recipe_id, score, words.get(recipe_id), distances.get(recipe_id))
        for recipe_id, score in scores.items()
    ]
    return sorted(found, key=lambda one: (-one.score, str(one.recipe_id)))
