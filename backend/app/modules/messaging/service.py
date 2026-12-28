"""Read and write private messages. Every function starts from the person who asks."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import case, exists, func, literal, or_, select, tuple_
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.core.errors import ApiError
from app.modules.accounts.models import Profile, User
from app.modules.catalog.cursor import decode_cursor, encode_cursor
from app.modules.catalog.schemas import AuthorName
from app.modules.community.models import Block
from app.modules.community.people import find_other, may_start
from app.modules.messaging.models import Conversation, ConversationRead, Message
from app.modules.messaging.schemas import ConversationItem, ConversationPage, MessageItem
from app.modules.notifications.models import Kind
from app.modules.notifications.service import mark_read, notify

PAGE = 30
MOST_CONVERSATIONS = 100


def _find(db: Session, one: UUID, other: UUID) -> Conversation | None:
    first, second = sorted((one, other))
    return db.scalar(
        select(Conversation).where(Conversation.first_id == first, Conversation.second_id == second)
    )


def _may_write(db: Session, sender: UUID, other: UUID, conversation: Conversation | None) -> bool:
    """A follower writes first. The other one answers for as long as the follower may write."""
    return may_start(db, sender, other) or (
        conversation is not None and may_start(db, other, sender)
    )


def _describe(message: Message, user: User) -> MessageItem:
    return MessageItem(
        id=message.id,
        mine=message.sender_id == user.id,
        body=None if message.hidden_at else message.body,
        created_at=message.created_at,
    )


def list_conversations(db: Session, user: User) -> list[ConversationItem]:
    """Return the conversations, the latest first, without the people that the person blocks."""
    other = case(
        (Conversation.first_id == user.id, Conversation.second_id), else_=Conversation.first_id
    )
    read_at = (
        select(ConversationRead.read_at)
        .where(
            ConversationRead.conversation_id == Conversation.id,
            ConversationRead.user_id == user.id,
        )
        .scalar_subquery()
    )
    unread = (
        select(func.count())
        .where(
            Message.conversation_id == Conversation.id,
            Message.sender_id != user.id,
            Message.hidden_at.is_(None),
            Message.created_at > func.coalesce(read_at, literal(datetime.min)),
        )
        .scalar_subquery()
    )
    rows = db.execute(
        select(Conversation.updated_at, Profile, unread.label("unread"))
        .join(Profile, Profile.user_id == other)
        .where(
            or_(Conversation.first_id == user.id, Conversation.second_id == user.id),
            ~exists().where(Block.blocker_id == user.id, Block.blocked_id == other),
        )
        .order_by(Conversation.updated_at.desc())
        .limit(MOST_CONVERSATIONS)
    )
    return [
        ConversationItem(
            person=AuthorName.model_validate(profile), updated_at=updated_at, unread=count
        )
        for updated_at, profile, count in rows
    ]


def open_conversation(db: Session, user: User, handle: str, cursor: str | None) -> ConversationPage:
    """Return one page of messages, the latest first, and whether the person may write."""
    other = find_other(db, user, handle)
    conversation = _find(db, user.id, other)
    query = select(Message).where(Message.conversation_id == (conversation and conversation.id))
    if cursor is not None:
        place, last_id = decode_cursor(cursor, datetime)
        query = query.where(
            tuple_(Message.created_at, Message.id) < tuple_(literal(place), literal(last_id))
        )
    messages = list(
        db.scalars(query.order_by(Message.created_at.desc(), Message.id.desc()).limit(PAGE + 1))
    )
    shown = messages[:PAGE]
    last = shown[-1] if len(messages) > PAGE else None
    return ConversationPage(
        person=AuthorName.model_validate(db.get_one(Profile, other)),
        may_write=_may_write(db, user.id, other, conversation),
        messages=[_describe(message, user) for message in shown],
        next_cursor=encode_cursor(last.created_at, last.id) if last else None,
    )


def send_message(db: Session, user: User, handle: str, key: UUID, body: str) -> MessageItem:
    """Send some words, if the other one accepts them now."""
    other = find_other(db, user, handle)
    sent = db.scalar(
        select(Message).where(Message.sender_id == user.id, Message.request_key == key)
    )
    if sent:
        return _describe(sent, user)
    if not _may_write(db, user.id, other, _find(db, user.id, other)):
        raise ApiError(403, "message_refused", "This person does not accept your messages.")
    first, second = sorted((user.id, other))
    conversation_id = db.scalar(
        insert(Conversation)
        .values(first_id=first, second_id=second)
        .on_conflict_do_update(
            index_elements=["first_id", "second_id"], set_={"updated_at": func.now()}
        )
        .returning(Conversation.id)
    )
    message_id = db.scalar(
        insert(Message)
        .values(conversation_id=conversation_id, sender_id=user.id, request_key=key, body=body)
        .on_conflict_do_nothing()
        .returning(Message.id)
    )
    if message_id is None:
        # The same request arrived twice at once, and the other one won.
        query = select(Message).where(Message.sender_id == user.id, Message.request_key == key)
        return _describe(db.scalars(query).one(), user)
    notify(db, other, Kind.MESSAGE, actor_id=user.id)
    return _describe(db.get_one(Message, message_id), user)


def read_conversation(db: Session, user: User, handle: str) -> None:
    """Remember that the person has read everything until now."""
    other = find_other(db, user, handle)
    conversation = _find(db, user.id, other)
    if conversation is None:
        return
    values = {"read_at": func.clock_timestamp()}
    statement = insert(ConversationRead).values(
        conversation_id=conversation.id, user_id=user.id, **values
    )
    db.execute(
        statement.on_conflict_do_update(index_elements=["conversation_id", "user_id"], set_=values)
    )
    mark_read(db, user.id, Kind.MESSAGE, other)
