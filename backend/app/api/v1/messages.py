"""Private messages and notifications."""

import re
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Header, Query
from pydantic import BaseModel

from app.api.v1.dependencies import CurrentUser, Db, Limiter
from app.modules.messaging import service as messaging
from app.modules.messaging.schemas import (
    ConversationList,
    ConversationPage,
    MessageItem,
    MessageText,
)
from app.modules.notifications import service as notifications
from app.modules.notifications.service import NotificationPage

router = APIRouter(tags=["messages"])

Cursor = Annotated[str | None, Query(max_length=300)]
RequestKey = Annotated[UUID, Header(alias="Idempotency-Key")]

_LINK = re.compile(r"https?://|www\.", re.IGNORECASE)


class Unread(BaseModel):
    """How many notifications wait."""

    count: int


@router.get("/conversations", operation_id="listConversations")
def list_conversations(user: CurrentUser, db: Db) -> ConversationList:
    """List the conversations of the person."""
    return ConversationList(items=messaging.list_conversations(db, user))


@router.get("/conversations/{handle}", operation_id="getConversation")
def get_conversation(
    handle: str, user: CurrentUser, db: Db, cursor: Cursor = None
) -> ConversationPage:
    """Return the messages with one person."""
    return messaging.open_conversation(db, user, handle, cursor)


@router.post("/conversations/{handle}/messages", operation_id="sendMessage", status_code=201)
def send_message(
    handle: str, body: MessageText, key: RequestKey, user: CurrentUser, db: Db, limiter: Limiter
) -> MessageItem:
    """Send some words. The same key again returns the message that was already sent."""
    limiter.hit("message", str(user.id), limit=60, seconds=3600)
    if _LINK.search(body.body):
        limiter.hit("message-link", str(user.id), limit=10, seconds=3600)
    return messaging.send_message(db, user, handle, key, body.body)


@router.post("/conversations/{handle}/read", operation_id="readConversation", status_code=204)
def read_conversation(handle: str, user: CurrentUser, db: Db) -> None:
    """Remember that everything was read."""
    messaging.read_conversation(db, user, handle)


@router.get("/me/notifications", operation_id="listNotifications")
def list_notifications(user: CurrentUser, db: Db, cursor: Cursor = None) -> NotificationPage:
    """List what happened."""
    return notifications.list_notifications(db, user.id, cursor)


@router.get("/me/notifications/unread", operation_id="countUnread")
def count_unread(user: CurrentUser, db: Db) -> Unread:
    """Count what the person has not read."""
    return Unread(count=notifications.count_unread(db, user.id))


@router.post("/me/notifications/read", operation_id="readNotifications", status_code=204)
def read_notifications(user: CurrentUser, db: Db) -> None:
    """Mark everything as read."""
    notifications.mark_read(db, user.id)
