"""Tables of the homes. What people share there stays in the rows of each one."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import ForeignKey, func, text
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.orm import Base
from app.modules.accounts.models import User


class Home(Base):
    """A home. It has one link at a time, and forgets it once someone came in."""

    __tablename__ = "homes"

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("uuidv7()"))
    name: Mapped[str]
    link_hash: Mapped[bytes | None] = mapped_column(unique=True)
    link_until: Mapped[datetime | None]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


class HomeMember(Base):
    """Someone who lives there. One person has one home."""

    __tablename__ = "home_members"

    user_id: Mapped[UUID] = mapped_column(ForeignKey(User.id, ondelete="CASCADE"), primary_key=True)
    home_id: Mapped[UUID] = mapped_column(ForeignKey(Home.id, ondelete="CASCADE"), index=True)
    joined_at: Mapped[datetime] = mapped_column(server_default=func.now())
