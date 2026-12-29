"""Tables of the notifications."""

from datetime import datetime
from enum import StrEnum
from typing import Literal
from uuid import UUID

from sqlalchemy import ARRAY, ForeignKey, Index, Text, func, text
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.orm import Base
from app.modules.accounts.models import User
from app.modules.catalog.models import Recipe


class Kind(StrEnum):
    """What happened."""

    FOLLOW = "follow"
    COMMENT = "comment"
    MESSAGE = "message"
    APPROVED = "approved"
    RETURNED = "returned"
    # A decision about something that the person wrote.
    MODERATION = "moderation"
    # Someone opened the link of a shared dinner.
    DINNER = "dinner"
    # Someone opened a postcard for the first time.
    POSTCARD = "postcard"
    # Someone booked a table for an evening.
    BOOKING = "booking"
    # The day of a capsule has come.
    CAPSULE = "capsule"
    # Someone joined the home.
    HOME = "home"
    # The home is asked what to eat.
    VOTE = "vote"
    # The home has chosen a dish.
    WINNER = "winner"
    # Something must be done today for a meal of the next days.
    REMINDER = "reminder"


# A person can refuse these. The others are about their own recipes and rights.
Mutable = Literal["follow", "comment", "message", "reminder"]


class Notification(Base):
    """Something to know. It holds no text: what it points to can change or disappear."""

    __tablename__ = "notifications"

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("uuidv7()"))
    user_id: Mapped[UUID] = mapped_column(ForeignKey(User.id, ondelete="CASCADE"))
    kind: Mapped[str]
    actor_id: Mapped[UUID | None] = mapped_column(
        ForeignKey(User.id, ondelete="CASCADE"), index=True
    )
    recipe_id: Mapped[UUID | None] = mapped_column(
        ForeignKey(Recipe.id, ondelete="CASCADE"), index=True
    )
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    read_at: Mapped[datetime | None]


Index("ix_notifications_latest", Notification.user_id, Notification.created_at.desc())
# The same event again, before the first one was read, is one line.
Index(
    "uq_notifications_unread",
    Notification.user_id,
    Notification.kind,
    Notification.actor_id,
    Notification.recipe_id,
    unique=True,
    postgresql_where=Notification.read_at.is_(None),
    postgresql_nulls_not_distinct=True,
)


class MutedKinds(Base):
    """What a person does not want to hear about."""

    __tablename__ = "muted_notifications"

    user_id: Mapped[UUID] = mapped_column(ForeignKey(User.id, ondelete="CASCADE"), primary_key=True)
    kinds: Mapped[list[str]] = mapped_column(ARRAY(Text))
