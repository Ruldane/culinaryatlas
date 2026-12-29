"""Table of the capsules. They stay until their author deletes them."""

from datetime import date, datetime
from uuid import UUID

from sqlalchemy import ForeignKey, func, text
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.orm import Base
from app.modules.accounts.models import User
from app.modules.catalog.models import Recipe


class Capsule(Base):
    """Words for someone, on a later day. The voice is a file of the private store."""

    __tablename__ = "capsules"

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("uuidv7()"))
    user_id: Mapped[UUID] = mapped_column(ForeignKey(User.id, ondelete="CASCADE"), index=True)
    recipe_id: Mapped[UUID | None] = mapped_column(
        ForeignKey(Recipe.id, ondelete="SET NULL"), index=True
    )
    link_hash: Mapped[bytes] = mapped_column(unique=True)
    recipient: Mapped[str]
    words: Mapped[str]
    voice_key: Mapped[str | None]
    voice_type: Mapped[str | None]
    opens_on: Mapped[date]
    announced_at: Mapped[datetime | None]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
