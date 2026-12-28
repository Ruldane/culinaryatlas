"""Turn texts into vectors, with an open source model that runs beside the application."""

import hashlib
import math
import re
from dataclasses import dataclass
from typing import Protocol

import httpx2

from app.core.config import Settings
from app.infrastructure.vectors import DIMENSION
from app.modules.outbox.service import TryLaterError

BATCH = 16
TIMEOUT_SECONDS = 60


@dataclass(frozen=True)
class Habits:
    """What one model needs, and how its distances read."""

    before_question: str = ""
    before_text: str = ""
    # Beyond this distance, the question is about something else. Measured, not guessed: run
    # "python -m app.manage evaluate-search" before changing it or adding a model.
    farthest: float = 1.0


HABITS = {"intfloat/multilingual-e5-small": Habits("query: ", "passage: ", farthest=0.19)}


class EmbeddingsUnavailableError(TryLaterError):
    """The model does not answer. The search by words still works."""


class Embedder(Protocol):
    """A model that places texts of close meaning near each other."""

    model: str
    farthest: float

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        """Return one vector per text to be found later."""

    def embed_question(self, question: str) -> list[float]:
        """Return the vector of what someone is looking for."""


class EmbeddingService:
    """Text Embeddings Inference, in its own container."""

    def __init__(self, url: str, model: str, transport: httpx2.BaseTransport | None = None) -> None:
        self.model = model
        self._habits = HABITS.get(model, Habits())
        self.farthest = self._habits.farthest
        self._client = httpx2.Client(base_url=url, timeout=TIMEOUT_SECONDS, transport=transport)

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        """Return one vector per text, a few texts at a time."""
        vectors: list[list[float]] = []
        for start in range(0, len(texts), BATCH):
            vectors += self._ask(
                [self._habits.before_text + text for text in texts[start : start + BATCH]]
            )
        return vectors

    def embed_question(self, question: str) -> list[float]:
        """Return the vector of a question."""
        return self._ask([self._habits.before_question + question])[0]

    def _ask(self, inputs: list[str]) -> list[list[float]]:
        try:
            answer = self._client.post(
                "/embed", json={"inputs": inputs, "normalize": True, "truncate": True}
            )
            answer.raise_for_status()
            vectors: list[list[float]] = answer.json()
        except (httpx2.HTTPError, ValueError) as error:
            raise EmbeddingsUnavailableError("the embedding model does not answer") from error
        if len(vectors) != len(inputs) or any(len(vector) != DIMENSION for vector in vectors):
            raise EmbeddingsUnavailableError("the embedding model gave an unexpected answer")
        return vectors


class FakeEmbedder:
    """Vectors made of the words alone. For tests: it knows nothing about meaning."""

    model = "fake"
    farthest = 1.0

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        """Return one vector per text."""
        return [self.embed_question(text) for text in texts]

    def embed_question(self, question: str) -> list[float]:
        """Count the words, each one at a place that depends on its letters."""
        vector = [0.0] * DIMENSION
        for word in re.findall(r"\w+", question.lower()) or ["empty"]:
            place = int.from_bytes(hashlib.sha256(word.encode()).digest()[:4])
            vector[place % DIMENSION] += 1.0
        length = math.hypot(*vector)
        return [number / length for number in vector]


def create_embedder(settings: Settings) -> Embedder | None:
    """Return the model of the settings, or nothing: the search then uses the words alone."""
    if settings.embeddings_url == "fake":
        return FakeEmbedder()
    if not settings.embeddings_url:
        return None
    return EmbeddingService(settings.embeddings_url, settings.embeddings_model)
