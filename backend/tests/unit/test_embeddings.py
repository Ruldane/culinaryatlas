"""The adapter of the embedding model, without a network."""

import json

import httpx2
import pytest

from app.infrastructure.embeddings import EmbeddingService, EmbeddingsUnavailableError

MODEL = "intfloat/multilingual-e5-small"


def service(answer: httpx2.Response | Exception, asked: list[list[str]]) -> EmbeddingService:
    def handle(request: httpx2.Request) -> httpx2.Response:
        inputs = json.loads(request.content)["inputs"]
        asked.append(inputs)
        if isinstance(answer, Exception):
            raise answer
        if answer.status_code != 200 or answer.content:
            return answer
        return httpx2.Response(200, json=[[0.1] * 384 for _ in inputs])

    return EmbeddingService("http://embeddings", MODEL, httpx2.MockTransport(handle))


def test_texts_are_sent_in_small_groups_with_the_words_that_the_model_expects() -> None:
    asked: list[list[str]] = []
    model = service(httpx2.Response(200), asked)

    assert len(model.embed_texts([str(number) for number in range(20)])) == 20
    assert len(model.embed_question("soup")) == 384
    assert [len(inputs) for inputs in asked] == [16, 4, 1]
    assert (asked[0][0], asked[2][0]) == ("passage: 0", "query: soup")


@pytest.mark.parametrize(
    "answer",
    [
        httpx2.Response(503, text="loading"),
        httpx2.Response(200, text="not json"),
        httpx2.Response(200, json=[[0.1, 0.2]]),
        httpx2.Response(200, json=[]),
        httpx2.ConnectError("down"),
    ],
)
def test_a_wrong_answer_means_try_later(answer: httpx2.Response | Exception) -> None:
    with pytest.raises(EmbeddingsUnavailableError):
        service(answer, []).embed_question("soup")
