"""What the endpoints of the messages receive and return."""

from datetime import datetime
from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.modules.catalog.schemas import AuthorName
from app.modules.community.schemas import words


class MessageText(BaseModel):
    """What to send. Text only: no file, and links are not opened by the site."""

    model_config = ConfigDict(extra="forbid")

    body: Annotated[str, words(2000)]


class MessageItem(BaseModel):
    """A message. Without a body, an administrator removed it."""

    id: UUID
    mine: bool
    body: str | None
    created_at: datetime


class ConversationItem(BaseModel):
    """A conversation in the list."""

    person: AuthorName
    updated_at: datetime
    unread: int


class ConversationList(BaseModel):
    """The conversations of the person, the latest first."""

    items: list[ConversationItem]


class ConversationPage(BaseModel):
    """One page of a conversation, the latest message first."""

    person: AuthorName
    may_write: bool
    messages: list[MessageItem]
    next_cursor: str | None
