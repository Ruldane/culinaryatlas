"""The adapter of the Wikimedia projects, without a network."""

import json
import urllib.error
import urllib.request
from email.message import Message
from io import BytesIO

import pytest

from app.modules.imports.source import PhotoFile, SourceUnavailableError
from app.modules.imports.wikimedia import MAX_PHOTO_BYTES, Wikimedia

PAGE = {
    "query": {
        "rightsinfo": {"url": "https://creativecommons.org/licenses/by-sa/4.0/"},
        "pages": [
            {
                "title": "Cookbook:Soup",
                "canonicalurl": "https://en.wikibooks.org/wiki/Cookbook:Soup",
                "revisions": [{"revid": 7, "slots": {"main": {"content": "words"}}}],
            }
        ],
    }
}
MISSING = {"query": {"rightsinfo": {"url": ""}, "pages": [{"title": "X", "missing": True}]}}


class Site:
    """Answers in order, and remembers what was asked."""

    def __init__(self, *answers: bytes | Exception) -> None:
        self.answers = list(answers)
        self.asked: list[urllib.request.Request] = []
        self.waits: list[float] = []

    def send(self, request: urllib.request.Request) -> BytesIO:
        self.asked.append(request)
        answer = self.answers.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return BytesIO(answer)

    def client(self) -> Wikimedia:
        return Wikimedia(self.send, self.waits.append)


def slow_down(code: int, wait: str | None) -> urllib.error.HTTPError:
    headers = Message()
    if wait:
        headers["Retry-After"] = wait
    return urllib.error.HTTPError("https://en.wikibooks.org", code, "", headers, BytesIO())


def photo(url: str) -> PhotoFile:
    return PhotoFile(url, "", "", "", "")


def test_a_page_is_read_and_a_pause_follows() -> None:
    site = Site(json.dumps(PAGE).encode())

    page = site.client().find_page("Cookbook:Soup")

    assert page is not None
    assert (page.revision, page.markup) == ("7", "words")
    assert site.asked[0].host == "en.wikibooks.org"
    assert site.waits == [1.5]


def test_a_missing_page_is_not_an_error() -> None:
    assert Site(json.dumps(MISSING).encode()).client().find_page("X") is None


def test_the_site_can_ask_for_patience() -> None:
    site = Site(slow_down(429, "12"), json.dumps(PAGE).encode())

    assert site.client().find_page("Cookbook:Soup")
    assert site.waits == [12, 1.5]


@pytest.mark.parametrize(
    "answer",
    [
        slow_down(429, "3600"),
        slow_down(429, None),
        slow_down(302, None),
        slow_down(500, "1"),
        TimeoutError(),
        b'{"error": {}}',
    ],
)
def test_other_problems_are_left_for_later(answer: bytes | Exception) -> None:
    site = Site(answer)

    with pytest.raises(SourceUnavailableError):
        site.client().find_page("Cookbook:Soup")
    assert len(site.asked) == 1


@pytest.mark.parametrize(
    ("answer", "seconds"),
    [
        (slow_down(429, "3600"), 3600),
        (slow_down(503, "99999999"), 86_400),
        (slow_down(429, "Mon, 28 Dec 2026 20:00:00 GMT"), 600),
        (slow_down(429, None), 600),
        (slow_down(500, None), 60),
        (TimeoutError(), 60),
    ],
)
def test_the_wait_that_the_site_asks_for_is_passed_on(answer: Exception, seconds: int) -> None:
    with pytest.raises(SourceUnavailableError) as caught:
        Site(answer).client().find_page("Cookbook:Soup")

    assert caught.value.seconds == seconds


@pytest.mark.parametrize(
    "url",
    [
        "http://upload.wikimedia.org/a.jpg",
        "https://upload.wikimedia.org:8080/a.jpg",
        "https://upload.wikimedia.org@example.org/a.jpg",
        "https://169.254.169.254/latest",
        "file:///etc/passwd",
    ],
)
def test_another_address_is_never_opened(url: str) -> None:
    site = Site(b"")

    with pytest.raises(SourceUnavailableError):
        site.client().download(photo(url))
    assert site.asked == []


def test_a_file_that_is_too_long_is_refused() -> None:
    site = Site(b"x" * (MAX_PHOTO_BYTES + 1))

    with pytest.raises(SourceUnavailableError):
        site.client().download(photo("https://upload.wikimedia.org/a.jpg"))


@pytest.mark.parametrize(
    ("page", "name"),
    [
        ({"title": "Ndole", "pageimage": "Ndole_plate.JPG"}, "Ndole_plate.JPG"),
        ({"title": "Ndole", "pageimage": "Map_of_Cameroon.svg"}, None),
        ({"title": "Ndole"}, None),
        ({"title": "Nothing", "missing": True}, None),
    ],
)
def test_the_photo_of_an_article_is_a_free_photo(page: dict[str, object], name: str | None) -> None:
    site = Site(json.dumps({"query": {"pages": [page]}}).encode())

    assert site.client().find_article_photo("Ndole") == name

    (request,) = site.asked
    assert request.full_url.startswith("https://en.wikipedia.org/w/api.php?")
    assert "pilicense=free" in request.full_url
