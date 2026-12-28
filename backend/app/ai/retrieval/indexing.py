"""Compute the vectors of the published recipes, in the worker."""

from typing import Any
from uuid import UUID

from sqlalchemy import delete, select
from sqlalchemy.orm import Session, selectinload

from app.ai.retrieval.models import ChunkKind, RetrievalChunk
from app.infrastructure.embeddings import Embedder
from app.infrastructure.orm import SessionFactory
from app.modules.catalog.models import Recipe, RecipeVersion
from app.modules.catalog.search_index import EMBED
from app.modules.outbox.service import Handler

# The model reads at most 512 pieces of words. The rest would be cut anyway.
LONGEST_TEXT = 1800
RECIPES_AT_ONCE = 10


def describe(version: RecipeVersion) -> dict[ChunkKind, str]:
    """Write the texts that stand for a recipe."""
    places = ", ".join([country.name for country in version.countries] + _names(version.terms))
    ingredients = ", ".join(line.name for line in version.ingredients)
    method = " ".join(step.instruction for step in version.steps)
    return {
        ChunkKind.OVERVIEW: f"{version.title}. {places}. {version.description}"[:LONGEST_TEXT],
        ChunkKind.INGREDIENTS: f"{version.title}: {ingredients}"[:LONGEST_TEXT],
        ChunkKind.METHOD: f"{version.title}. {method}"[:LONGEST_TEXT],
    }


def _names(terms: list[Any]) -> list[str]:
    return [term.name for term in terms]


def embed_recipes(db: Session, embedder: Embedder, recipe_id: UUID | None = None) -> int:
    """Compute what is missing for one recipe or for all. Return how many were done."""
    # A version never changes, so its vectors are computed once for each model.
    done = select(RetrievalChunk.version_id).where(RetrievalChunk.model == embedder.model)
    missing = (
        select(RecipeVersion)
        .join(Recipe, Recipe.published_version_id == RecipeVersion.id)
        .where(RecipeVersion.id.not_in(done))
        .order_by(RecipeVersion.id)
        .limit(RECIPES_AT_ONCE)
        .options(
            selectinload(RecipeVersion.countries),
            selectinload(RecipeVersion.terms),
            selectinload(RecipeVersion.ingredients),
            selectinload(RecipeVersion.steps),
        )
    )
    if recipe_id:
        missing = missing.where(Recipe.id == recipe_id)
    versions = db.scalars(missing).all()
    parts = [
        (version.id, kind, text) for version in versions for kind, text in describe(version).items()
    ]
    vectors = embedder.embed_texts([text for _, _, text in parts])
    for (version_id, kind, text), vector in zip(parts, vectors, strict=True):
        db.merge(
            RetrievalChunk(
                version_id=version_id, model=embedder.model, kind=kind, text=text, embedding=vector
            )
        )
    db.flush()
    return len(versions)


class EmbeddingWork:
    """The part of the search that the worker prepares."""

    def __init__(self, factory: SessionFactory, embedder: Embedder | None) -> None:
        self._factory = factory
        self._embedder = embedder

    def handlers(self) -> dict[str, Handler]:
        """Return the work by kind."""
        return {EMBED: self._embed}

    def _embed(self, payload: dict[str, Any]) -> None:
        if self._embedder is None:
            return
        recipe_id = UUID(payload["recipe_id"]) if "recipe_id" in payload else None
        while True:
            with self._factory.begin() as db:
                done = embed_recipes(db, self._embedder, recipe_id)
                if done < RECIPES_AT_ONCE:
                    self._forget_old_versions(db)
                    return

    def _forget_old_versions(self, db: Session) -> None:
        published = select(Recipe.published_version_id).where(
            Recipe.published_version_id.is_not(None)
        )
        db.execute(delete(RetrievalChunk).where(RetrievalChunk.version_id.not_in(published)))
