"""Table of the shared dinners."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import ForeignKey, func, text
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.orm import Base
from app.modules.accounts.models import User
from app.modules.catalog.models import Recipe


class Dinner(Base):
    """One dish, one hour, two kitchens. The guest needs no account, only the link."""

    __tablename__ = "dinners"

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("uuidv7()"))
    user_id: Mapped[UUID] = mapped_column(ForeignKey(User.id, ondelete="CASCADE"), index=True)
    recipe_id: Mapped[UUID] = mapped_column(ForeignKey(Recipe.id, ondelete="CASCADE"), index=True)
    link_hash: Mapped[bytes] = mapped_column(unique=True)
    serve_at: Mapped[datetime]
    host_steps: Mapped[int] = mapped_column(server_default="0")
    host_seated: Mapped[bool] = mapped_column(server_default="false")
    guest_name: Mapped[str | None]
    guest_joined: Mapped[bool] = mapped_column(server_default="false")
    guest_steps: Mapped[int] = mapped_column(server_default="0")
    guest_seated: Mapped[bool] = mapped_column(server_default="false")
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
