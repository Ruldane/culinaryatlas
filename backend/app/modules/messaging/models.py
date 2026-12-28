"""Tables of the private messages. Only the two people of a conversation read them."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKey, Index, UniqueConstraint, func, text
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.orm import Base
from app.modules.accounts.models import User


class Conversation(Base):
    """What two people say to each other. The smaller identifier comes first."""

    __tablename__ = "conversations"
    __table_args__ = (
        UniqueConstraint("first_id", "second_id"),
        CheckConstraint("first_id < second_id", name="order"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("uuidv7()"))
    first_id: Mapped[UUID] = mapped_column(ForeignKey(User.id, ondelete="CASCADE"))
    second_id: Mapped[UUID] = mapped_column(ForeignKey(User.id, ondelete="CASCADE"), index=True)
    updated_at: Mapped[datetime] = mapped_column(server_default=func.now())


class ConversationRead(Base):
    """How far a person has read."""

    __tablename__ = "conversation_reads"

    conversation_id: Mapped[UUID] = mapped_column(
        ForeignKey(Conversation.id, ondelete="CASCADE"), primary_key=True
    )
    user_id: Mapped[UUID] = mapped_column(
        ForeignKey(User.id, ondelete="CASCADE"), primary_key=True, index=True
    )
    read_at: Mapped[datetime] = mapped_column(server_default=func.now())


class Message(Base):
    """Some words, never changed afterwards."""

    __tablename__ = "messages"
    __table_args__ = (UniqueConstraint("sender_id", "request_key"),)

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("uuidv7()"))
    conversation_id: Mapped[UUID] = mapped_column(ForeignKey(Conversation.id, ondelete="CASCADE"))
    sender_id: Mapped[UUID] = mapped_column(ForeignKey(User.id, ondelete="CASCADE"))
    # The same key twice is the same message, sent again by a hesitant network.
    request_key: Mapped[UUID]
    body: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(server_default=func.clock_timestamp())
    hidden_at: Mapped[datetime | None]


Index("ix_messages_latest", Message.conversation_id, Message.created_at.desc())
