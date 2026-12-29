"""Tables of the votes of a home."""

from datetime import date, datetime
from uuid import UUID

from sqlalchemy import ForeignKey, ForeignKeyConstraint, func, text
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.orm import Base
from app.modules.accounts.models import User
from app.modules.catalog.models import Recipe
from app.modules.homes.models import Home


class HomeVote(Base):
    """A question: what do we eat on this day?"""

    __tablename__ = "home_votes"

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("uuidv7()"))
    home_id: Mapped[UUID] = mapped_column(ForeignKey(Home.id, ondelete="CASCADE"), index=True)
    user_id: Mapped[UUID] = mapped_column(ForeignKey(User.id, ondelete="CASCADE"), index=True)
    day: Mapped[date]
    # Moved to now when the last person has voted.
    closes_at: Mapped[datetime]
    announced_at: Mapped[datetime | None]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


class VoteDish(Base):
    """One of the dishes."""

    __tablename__ = "home_vote_dishes"

    vote_id: Mapped[UUID] = mapped_column(
        ForeignKey(HomeVote.id, ondelete="CASCADE"), primary_key=True
    )
    recipe_id: Mapped[UUID] = mapped_column(
        ForeignKey(Recipe.id, ondelete="CASCADE"), primary_key=True, index=True
    )
    position: Mapped[int]


class Ballot(Base):
    """The choice of one person."""

    __tablename__ = "home_ballots"
    __table_args__ = (
        ForeignKeyConstraint(
            ["vote_id", "recipe_id"],
            [VoteDish.vote_id, VoteDish.recipe_id],
            ondelete="CASCADE",
        ),
    )

    vote_id: Mapped[UUID] = mapped_column(primary_key=True)
    user_id: Mapped[UUID] = mapped_column(
        ForeignKey(User.id, ondelete="CASCADE"), primary_key=True, index=True
    )
    recipe_id: Mapped[UUID]
