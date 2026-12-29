"""Read pages and photos of the Wikimedia projects through their public interface.

One request at a time, only to the hosts named here, and slower when the site asks for it.
"""

import json
import re
import time
import urllib.error
import urllib.request
from collections.abc import Callable
from http.client import HTTPMessage, HTTPResponse
from typing import IO, Any
from urllib.parse import urlencode, urlsplit

from app.modules.imports.source import PhotoFile, SourcePage, SourceUnavailableError

API = "https://en.wikibooks.org/w/api.php"
ARTICLES_API = "https://en.wikipedia.org/w/api.php"
HOSTS = frozenset(
    {"en.wikibooks.org", "en.wikipedia.org", "upload.wikimedia.org", "thumb.wikimedia.org"}
)
USER_AGENT = "recipe-import/0.1"
TIMEOUT_SECONDS = 20
PAUSE_SECONDS = 1.5
LONGEST_WAIT_SECONDS = 60
# How long the import stops when the site says "slow down" without saying for how long.
USUAL_PAUSE_SECONDS = 600
LONGEST_PAUSE_SECONDS = 86_400
# A drawing, a map or a video is not the photo of a dish.
PHOTO_NAMES = (".jpg", ".jpeg", ".png", ".webp")
MAX_PAGE_BYTES = 2 * 1024 * 1024
MAX_PHOTO_BYTES = 10 * 1024 * 1024
# One of the widths that the photo server prepares for everyone.
PHOTO_WIDTH = 1280


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """A redirect could lead anywhere, so none is followed."""

    def redirect_request(
        self,
        req: urllib.request.Request,
        fp: IO[bytes],
        code: int,
        msg: str,
        headers: HTTPMessage,
        newurl: str,
    ) -> None:
        return None


def _open(request: urllib.request.Request) -> HTTPResponse:
    opener = urllib.request.build_opener(_NoRedirect)
    answer: HTTPResponse = opener.open(request, timeout=TIMEOUT_SECONDS)
    return answer


class Wikimedia:
    """The cookbook and its photos."""

    def __init__(
        self,
        send: Callable[[urllib.request.Request], Any] = _open,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self._send = send
        self._sleep = sleep

    def find_page(self, title: str) -> SourcePage | None:
        """Return the current text of a page and the license of the site."""
        answer = self._ask(
            titles=title, redirects="1", meta="siteinfo", siprop="rightsinfo",
            prop="revisions|info", inprop="url", rvprop="ids|content", rvslots="main",
        )  # fmt: skip
        (page,) = answer["pages"]
        if "revisions" not in page:
            return None
        (revision,) = page["revisions"]
        return SourcePage(
            title=page["title"],
            url=page["canonicalurl"],
            revision=str(revision["revid"]),
            markup=revision["slots"]["main"]["content"],
            license_url=answer["rightsinfo"]["url"],
        )

    def find_photo(self, name: str) -> PhotoFile | None:
        """Return the address and the credits of a photo."""
        answer = self._ask(
            titles=f"File:{name}", prop="imageinfo", iiprop="url|extmetadata",
            iiurlwidth=str(PHOTO_WIDTH), iiextmetadatafilter="Artist|LicenseShortName|LicenseUrl",
        )  # fmt: skip
        (page,) = answer["pages"]
        if not page.get("imageinfo"):
            return None
        (info,) = page["imageinfo"]
        credits = {key: str(item["value"]) for key, item in info["extmetadata"].items()}
        return PhotoFile(
            url=info["thumburl"],
            page_url=info["descriptionurl"],
            author=credits.get("Artist", ""),
            license=credits.get("LicenseShortName", ""),
            license_url=credits.get("LicenseUrl", ""),
        )

    def find_article_photo(self, article: str) -> str | None:
        """Return the name of the free photo that illustrates an article, if it has one."""
        answer = self._ask(
            ARTICLES_API,
            titles=article, redirects="1", prop="pageimages", piprop="name", pilicense="free",
        )  # fmt: skip
        (page,) = answer["pages"]
        name = str(page.get("pageimage", ""))
        return name if name.lower().endswith(PHOTO_NAMES) else None

    def download(self, photo: PhotoFile) -> bytes:
        """Return the file of a photo."""
        return self._get(photo.url, MAX_PHOTO_BYTES)

    def _ask(self, api: str = API, /, **query: str) -> dict[str, Any]:
        shared = {"action": "query", "format": "json", "formatversion": "2"}
        content = self._get(f"{api}?{urlencode(query | shared)}", MAX_PAGE_BYTES)
        answer = json.loads(content)
        if "query" not in answer:
            raise SourceUnavailableError("the site gave no answer")
        result: dict[str, Any] = answer["query"]
        return result

    def _get(self, url: str, limit: int) -> bytes:
        parts = urlsplit(url)
        if parts.scheme != "https" or parts.netloc not in HOSTS:
            raise SourceUnavailableError("this address is not allowed")
        request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})  # noqa: S310
        try:
            try:
                content = self._read(request, limit)
            except urllib.error.HTTPError as error:
                self._wait_as_asked(error)
                content = self._read(request, limit)
        except urllib.error.HTTPError as error:
            pause = _read_pause(error)
            raise SourceUnavailableError("the site refuses to answer", seconds=pause) from error
        except OSError as error:
            raise SourceUnavailableError("the site does not answer") from error
        if len(content) > limit:
            raise SourceUnavailableError("the answer is too long")
        self._sleep(PAUSE_SECONDS)
        return content

    def _read(self, request: urllib.request.Request, limit: int) -> bytes:
        with self._send(request) as answer:
            content: bytes = answer.read(limit + 1)
        return content

    def _wait_as_asked(self, error: urllib.error.HTTPError) -> None:
        """Wait when the site says how long. Give up when it is long, or for another problem."""
        wait = error.headers.get("Retry-After", "")
        if error.code not in (429, 503) or not re.fullmatch(r"\d+", wait):
            raise error
        if int(wait) > LONGEST_WAIT_SECONDS:
            raise error
        self._sleep(int(wait))


def _read_pause(error: urllib.error.HTTPError) -> int:
    if error.code not in (429, 503):
        return 60
    wait = error.headers.get("Retry-After", "")
    seconds = int(wait) if re.fullmatch(r"\d+", wait) else USUAL_PAUSE_SECONDS
    return min(seconds, LONGEST_PAUSE_SECONDS)
