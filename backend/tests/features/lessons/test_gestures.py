"""F56: the gestures of the kitchen, in the words of the recipes."""

import pytest
from fastapi.testclient import TestClient

from app.modules.gestures.school import list_gestures


@pytest.mark.parametrize("language", ["en", "fr"])
def test_each_gesture_is_complete_in_both_languages(language: str) -> None:
    gestures = list_gestures(language)

    assert len({gesture.id for gesture in gestures}) == len(gestures) == 22
    words = [word for gesture in gestures for word in gesture.words]
    # One word leads to one gesture.
    assert len(set(words)) == len(words)
    for gesture in gestures:
        assert gesture.words, gesture.id
        assert all(word == word.lower().strip() for word in gesture.words)
        assert len(gesture.how) == 3
        assert all([gesture.name, gesture.what, gesture.watch, *gesture.how])


def test_words_with_two_meanings_are_left_out() -> None:
    words = {word for gesture in list_gestures("en") for word in gesture.words}

    # "Reduce the heat" and "fold the dough in three" are not these gestures.
    assert not words & {"reduce", "fold", "cream", "rest"}


def test_anyone_can_read_them(client: TestClient) -> None:
    english = client.get("/api/v1/gestures").json()["items"]
    french = client.get("/api/v1/gestures?language=fr").json()["items"]

    assert [one["id"] for one in english] == [one["id"] for one in french]
    assert next(one["name"] for one in french if one["id"] == "poach") == "Pocher"
    assert client.get("/api/v1/gestures?language=xx").status_code == 422
