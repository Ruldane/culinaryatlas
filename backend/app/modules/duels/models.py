"""Tables of the duels. A duel holds no words of its author."""

from datetime import date, datetime
from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKey, Index, func, text
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.orm import Base
from app.modules.accounts.models import User
from app.modules.catalog.models import Recipe


class Duel(Base):
    """Two recipes, until a day. It outlives the account that proposed it."""

    __tablename__ = "duels"
    __table_args__ = (CheckConstraint("left_id <> right_id", name="two_dishes"),)

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("uuidv7()"))
    user_id: Mapped[UUID | None] = mapped_column(
        ForeignKey(User.id, ondelete="SET NULL"), index=True
    )
    left_id: Mapped[UUID] = mapped_column(ForeignKey(Recipe.id, ondelete="CASCADE"), index=True)
    right_id: Mapped[UUID] = mapped_column(ForeignKey(Recipe.id, ondelete="CASCADE"), index=True)
    closes_on: Mapped[date]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


# The same two dishes meet once, whichever comes first.
Index(
    "uq_duels_pair",
    func.least(Duel.left_id, Duel.right_id),
    func.greatest(Duel.left_id, Duel.right_id),
    unique=True,
)


class DuelVote(Base):
    """The choice of one person who cooked both."""

    __tablename__ = "duel_votes"

    duel_id: Mapped[UUID] = mapped_column(ForeignKey(Duel.id, ondelete="CASCADE"), primary_key=True)
    user_id: Mapped[UUID] = mapped_column(
        ForeignKey(User.id, ondelete="CASCADE"), primary_key=True, index=True
    )
    for_left: Mapped[bool]
    voted_at: Mapped[datetime] = mapped_column(server_default=func.now(), onupdate=func.now())
