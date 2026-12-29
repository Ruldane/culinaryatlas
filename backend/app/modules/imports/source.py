"""What an import needs from the site that it reads, whatever the site."""

from dataclasses import dataclass
from typing import Protocol

from app.modules.outbox.service import TryLaterError


class SourceUnavailableError(TryLaterError):
    """The site does not answer. The work is tried again later."""


@dataclass(frozen=True)
class SourcePage:
    """A page at one moment."""

    title: str
    url: str
    revision: str
    markup: str
    license_url: str


@dataclass(frozen=True)
class PhotoFile:
    """A photo and its credits, as the site states them."""

    url: str
    page_url: str
    author: str
    license: str
    license_url: str


class RecipeSource(Protocol):
    """A site whose license lets us show its recipes."""

    def find_page(self, title: str) -> SourcePage | None:
        """Return a page, or nothing when it does not exist."""

    def find_photo(self, name: str) -> PhotoFile | None:
        """Return the address and the credits of a photo."""

    def find_article_photo(self, article: str) -> str | None:
        """Return the name of the free photo that illustrates an article, if it has one."""

    def download(self, photo: PhotoFile) -> bytes:
        """Return the file of a photo."""
