"""What stays of a deleted account: a number that names nobody."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import func
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.orm import Base


class ErasedAccount(Base):
    """Kept as long as the backups, which still hold the account."""

    __tablename__ = "erased_accounts"

    user_id: Mapped[UUID] = mapped_column(primary_key=True)
    erased_at: Mapped[datetime] = mapped_column(server_default=func.now(), index=True)
