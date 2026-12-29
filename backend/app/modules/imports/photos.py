"""Bring a photo from the approved library, with the name of its author."""

from app.core.errors import ApiError
from app.infrastructure.orm import SessionFactory
from app.infrastructure.storage import FileStore
from app.modules.imports.rights import read_photo_credits
from app.modules.imports.source import RecipeSource
from app.modules.media.service import MediaWork, is_ready, receive
from app.modules.studio.content import DraftPhoto


class PhotoFinder:
    """Photos that the site may show. A recipe without a photo is still good."""

    def __init__(
        self, factory: SessionFactory, store: FileStore, source: RecipeSource, media: MediaWork
    ) -> None:
        self._factory = factory
        self._store = store
        self._source = source
        self._media = media

    def fetch(self, name: str, title: str) -> DraftPhoto | None:
        """Return the photo when its license allows it."""
        photo = self._source.find_photo(name)
        credits = read_photo_credits(photo) if photo else None
        if photo is None or credits is None:
            return None
        try:
            with self._factory.begin() as db:
                media_id = receive(db, self._store, self._source.download(photo), None).id
        except ApiError:
            return None
        self._media.prepare(media_id)
        with self._factory() as db:
            if not is_ready(db, media_id):
                return None
        return DraftPhoto(media_id=media_id, alt_text=title, rights="licensed", **credits)

    def fetch_for_article(self, article: str, title: str) -> DraftPhoto | None:
        """Return the photo that illustrates an article of the encyclopedia."""
        name = self._source.find_article_photo(article)
        return self.fetch(name, title) if name else None
