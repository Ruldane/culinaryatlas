"""Tables of the reports and of the decisions about them."""

from datetime import datetime
from enum import StrEnum
from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKey, Index, func, text
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.orm import Base
from app.modules.accounts.models import User


class Target(StrEnum):
    """What a person can report."""

    RECIPE = "recipe"
    COMMENT = "comment"
    MESSAGE = "message"
    PERSON = "person"


class Reason(StrEnum):
    """Why."""

    UNSAFE = "unsafe"
    HARASSMENT = "harassment"
    SPAM = "spam"
    RIGHTS = "rights"
    OTHER = "other"


class Action(StrEnum):
    """What an administrator did."""

    # The report was read, and nothing changed.
    DISMISSED = "dismissed"
    # The recipe, comment or message disappeared.
    HIDDEN = "hidden"
    # The account was closed.
    SUSPENDED = "suspended"
    # One of the two decisions above was undone.
    UNDONE = "undone"
    # An appeal was read, and the decision stays.
    UPHELD = "upheld"


class Report(Base):
    """What someone wants an administrator to look at."""

    __tablename__ = "reports"
    __table_args__ = (
        CheckConstraint("target IN ('recipe', 'comment', 'message', 'person')", name="target"),
        CheckConstraint(
            "reason IN ('unsafe', 'harassment', 'spam', 'rights', 'other')", name="reason"
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("uuidv7()"))
    reporter_id: Mapped[UUID | None] = mapped_column(ForeignKey(User.id, ondelete="SET NULL"))
    target: Mapped[str]
    # Not a foreign key: the report outlives what it is about.
    target_id: Mapped[UUID]
    # Who wrote it.
    person_id: Mapped[UUID | None] = mapped_column(
        ForeignKey(User.id, ondelete="SET NULL"), index=True
    )
    # The words at the time of the report. The author can change or delete them afterwards.
    excerpt: Mapped[str]
    reason: Mapped[str]
    note: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    closed_at: Mapped[datetime | None]


Index(
    "uq_reports_open",
    Report.reporter_id,
    Report.target,
    Report.target_id,
    unique=True,
    postgresql_where=Report.closed_at.is_(None),
)


class ModerationAction(Base):
    """One decision. Rows are only ever added."""

    __tablename__ = "moderation_actions"
    __table_args__ = (
        CheckConstraint(
            "action IN ('dismissed', 'hidden', 'suspended', 'undone', 'upheld')", name="action"
        ),
        CheckConstraint("target IN ('recipe', 'comment', 'message', 'person')", name="target"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("uuidv7()"))
    moderator_id: Mapped[UUID | None] = mapped_column(
        ForeignKey(User.id, ondelete="SET NULL"), index=True
    )
    action: Mapped[str]
    target: Mapped[str]
    target_id: Mapped[UUID]
    person_id: Mapped[UUID | None] = mapped_column(
        ForeignKey(User.id, ondelete="SET NULL"), index=True
    )
    excerpt: Mapped[str]
    # Said to the author too, except when nothing changed.
    note: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(server_default=func.clock_timestamp())


Index(
    "ix_moderation_actions_target",
    ModerationAction.target,
    ModerationAction.target_id,
    ModerationAction.created_at.desc(),
)


class Appeal(Base):
    """What the author answers to a decision, once."""

    __tablename__ = "appeals"

    action_id: Mapped[UUID] = mapped_column(
        ForeignKey(ModerationAction.id, ondelete="CASCADE"), primary_key=True
    )
    body: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    closed_at: Mapped[datetime | None]
