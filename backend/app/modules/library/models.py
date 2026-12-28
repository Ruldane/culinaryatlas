"""Tables of the recipes that a person keeps. Nobody else ever reads them."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import ForeignKey, Index, func, text
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.orm import Base
from app.modules.accounts.models import User
from app.modules.catalog.models import Recipe


class Favorite(Base):
    """A recipe that a person likes."""

    __tablename__ = "favorites"

    user_id: Mapped[UUID] = mapped_column(ForeignKey(User.id, ondelete="CASCADE"), primary_key=True)
    recipe_id: Mapped[UUID] = mapped_column(
        ForeignKey(Recipe.id, ondelete="CASCADE"), primary_key=True, index=True
    )
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


class Collection(Base):
    """A named list of recipes."""

    __tablename__ = "collections"

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("uuidv7()"))
    user_id: Mapped[UUID] = mapped_column(ForeignKey(User.id, ondelete="CASCADE"))
    name: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


Index("uq_collections_name", Collection.user_id, func.lower(Collection.name), unique=True)


class CollectionItem(Base):
    """A recipe in a collection."""

    __tablename__ = "collection_items"

    collection_id: Mapped[UUID] = mapped_column(
        ForeignKey(Collection.id, ondelete="CASCADE"), primary_key=True
    )
    recipe_id: Mapped[UUID] = mapped_column(
        ForeignKey(Recipe.id, ondelete="CASCADE"), primary_key=True, index=True
    )
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
