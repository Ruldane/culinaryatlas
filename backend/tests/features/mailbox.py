"""Run the background work, and keep the emails instead of sending them."""

import re
from email.message import EmailMessage

from sqlalchemy.orm import Session, sessionmaker

from app.ai.estimates.service import EstimateWork
from app.ai.kitchen.service import KitchenWork
from app.ai.orchestration.meter import Meter
from app.ai.orchestration.work import AssistantWork
from app.ai.photos.service import PhotoWork
from app.ai.providers.base import LanguageModel
from app.ai.providers.fake import FakeModel
from app.ai.retrieval.indexing import EmbeddingWork
from app.ai.translation.service import TranslationWork
from app.core.config import Settings
from app.infrastructure.embeddings import FakeEmbedder
from app.infrastructure.storage import FileStore
from app.modules.accounts.emails import AccountEmails
from app.modules.imports.classics import ClassicsWork
from app.modules.imports.photos import PhotoFinder
from app.modules.imports.work import ImportWork
from app.modules.media.service import MediaWork
from app.modules.outbox.service import process_outbox
from tests.features.imports.fake_library import FakeLibrary


class Mailbox:
    """Outgoing emails of the test."""

    def __init__(self, factory: sessionmaker[Session], settings: Settings) -> None:
        self._factory = factory
        self.messages: list[EmailMessage] = []
        self.broken = False
        # A test may put another model here, or none.
        self.model: LanguageModel | None = FakeModel()
        self.budget = settings.ai_daily_budget
        emails = AccountEmails(settings.app_base_url, factory, self._send)
        self._store = store = FileStore(settings)
        media = MediaWork(factory, store)
        self.library = FakeLibrary()
        imports = ImportWork(factory, store, self.library, media)
        classics = ClassicsWork(factory, PhotoFinder(factory, store, self.library, media))
        vectors = EmbeddingWork(factory, FakeEmbedder())
        self._handlers = (
            emails.handlers()
            | media.handlers()
            | imports.handlers()
            | classics.handlers()
            | vectors.handlers()
        )

    def _send(self, message: EmailMessage) -> None:
        if self.broken:
            raise ConnectionRefusedError("mail server is down")
        self.messages.append(message)

    def deliver(self) -> list[EmailMessage]:
        """Do the waiting work, and return the emails that it sent."""
        already = len(self.messages)
        assistant = AssistantWork(self._factory, FakeEmbedder(), self.model, self.budget)
        meter = Meter(self._factory, self.model, self.budget)
        photos = PhotoWork(self._factory, self._store, meter)
        kitchen = KitchenWork(self._factory, self._store, meter, FakeEmbedder())
        translations = TranslationWork(self._factory, meter)
        process_outbox(
            self._factory,
            self._handlers
            | assistant.handlers()
            | photos.handlers()
            | kitchen.handlers()
            | translations.handlers()
            | EstimateWork(self._factory, meter).handlers(),
        )
        return self.messages[already:]

    def link_token(self) -> str:
        """Return the token of the link in the only email that is waiting."""
        (message,) = self.deliver()
        match = re.search(r"#token=([\w-]+)", message.get_content())
        assert match, message.get_content()
        return match[1]
