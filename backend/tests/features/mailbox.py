"""Run the background work, and keep the emails instead of sending them."""

import re
from email.message import EmailMessage

from sqlalchemy.orm import Session, sessionmaker

from app.ai.retrieval.indexing import EmbeddingWork
from app.core.config import Settings
from app.infrastructure.embeddings import FakeEmbedder
from app.infrastructure.storage import FileStore
from app.modules.accounts.emails import AccountEmails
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
        emails = AccountEmails(settings.app_base_url, factory, self._send)
        store = FileStore(settings)
        media = MediaWork(factory, store)
        self.library = FakeLibrary()
        imports = ImportWork(factory, store, self.library, media)
        vectors = EmbeddingWork(factory, FakeEmbedder())
        self._handlers = (
            emails.handlers() | media.handlers() | imports.handlers() | vectors.handlers()
        )

    def _send(self, message: EmailMessage) -> None:
        if self.broken:
            raise ConnectionRefusedError("mail server is down")
        self.messages.append(message)

    def deliver(self) -> list[EmailMessage]:
        """Do the waiting work, and return the emails that it sent."""
        already = len(self.messages)
        process_outbox(self._factory, self._handlers)
        return self.messages[already:]

    def link_token(self) -> str:
        """Return the token of the link in the only email that is waiting."""
        (message,) = self.deliver()
        match = re.search(r"#token=([\w-]+)", message.get_content())
        assert match, message.get_content()
        return match[1]
