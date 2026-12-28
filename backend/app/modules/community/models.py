"""Tables of the community."""

from datetime import datetime
from enum import StrEnum
from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKey, func, text
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.orm import Base
from app.modules.accounts.models import User
from app.modules.catalog.models import Recipe


class MessagesFrom(StrEnum):
    """Who may write to a person. Nobody, until the person says otherwise."""

    NOBODY = "nobody"
    FOLLOWERS = "followers"


class ReactionKind(StrEnum):
    """What a reader can say of a recipe without words."""

    LOVED = "loved"
    COOKED = "cooked"


class Follow(Base):
    """A person who wants to see the new recipes of a cook."""

    __tablename__ = "follows"
    __table_args__ = (CheckConstraint("follower_id <> followed_id", name="not_self"),)

    follower_id: Mapped[UUID] = mapped_column(
        ForeignKey(User.id, ondelete="CASCADE"), primary_key=True
    )
    followed_id: Mapped[UUID] = mapped_column(
        ForeignKey(User.id, ondelete="CASCADE"), primary_key=True, index=True
    )
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


class Block(Base):
    """Two people who have nothing to do with each other. Only the first one knows."""

    __tablename__ = "blocks"
    __table_args__ = (CheckConstraint("blocker_id <> blocked_id", name="not_self"),)

    blocker_id: Mapped[UUID] = mapped_column(
        ForeignKey(User.id, ondelete="CASCADE"), primary_key=True
    )
    blocked_id: Mapped[UUID] = mapped_column(
        ForeignKey(User.id, ondelete="CASCADE"), primary_key=True, index=True
    )
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


class CommunitySettings(Base):
    """Who may write to a person. Without a row, nobody."""

    __tablename__ = "community_settings"
    __table_args__ = (
        CheckConstraint("messages_from IN ('nobody', 'followers')", name="messages_from"),
    )

    user_id: Mapped[UUID] = mapped_column(ForeignKey(User.id, ondelete="CASCADE"), primary_key=True)
    messages_from: Mapped[str] = mapped_column(server_default=text("'nobody'"))


class Comment(Base):
    """What a person says under a recipe."""

    __tablename__ = "comments"

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("uuidv7()"))
    recipe_id: Mapped[UUID] = mapped_column(ForeignKey(Recipe.id, ondelete="CASCADE"), index=True)
    author_id: Mapped[UUID] = mapped_column(ForeignKey(User.id, ondelete="CASCADE"), index=True)
    body: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    edited_at: Mapped[datetime | None]
    hidden_at: Mapped[datetime | None]


class Reaction(Base):
    """One word about a recipe, once for each person."""

    __tablename__ = "reactions"
    __table_args__ = (CheckConstraint("kind IN ('loved', 'cooked')", name="kind"),)

    recipe_id: Mapped[UUID] = mapped_column(
        ForeignKey(Recipe.id, ondelete="CASCADE"), primary_key=True
    )
    user_id: Mapped[UUID] = mapped_column(
        ForeignKey(User.id, ondelete="CASCADE"), primary_key=True, index=True
    )
    kind: Mapped[str] = mapped_column(primary_key=True)
