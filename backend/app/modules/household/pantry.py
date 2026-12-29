"""What is at home. Every function takes a person, and stays within their home."""

from collections.abc import Sequence
from datetime import UTC, date, datetime
from uuid import UUID

from sqlalchemy import case, func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errors import ApiError
from app.modules.accounts.models import User
from app.modules.catalog.foods import words_of
from app.modules.homes.sharing import is_ours, live_together, lock_home
from app.modules.household.models import PantryItem
from app.modules.household.schemas import NewPantryItem, PantryChange

MOST_ITEMS = 200


def key_of(name: str) -> str:
    """Return what "Eggs" and "egg" have in common."""
    return " ".join(words_of(name)) or name.lower()


def today() -> date:
    """Return the date in UTC. The page shows the dates in the time zone of the person."""
    return datetime.now(UTC).date()


def is_past(item: PantryItem) -> bool:
    """Tell whether the date that the person wrote is over. It says nothing about the food."""
    return item.expires_on is not None and item.expires_on < today()


def list_items(db: Session, user_id: UUID) -> Sequence[PantryItem]:
    """Return everything at home, what must be used first at the top."""
    return db.scalars(
        select(PantryItem)
        .where(is_ours(PantryItem.user_id, user_id))
        .order_by(PantryItem.expires_on.asc().nulls_last(), func.lower(PantryItem.name))
    ).all()


def add_items(db: Session, user_id: UUID, items: Sequence[NewPantryItem]) -> None:
    """Add things. What is there already, with the same unit, date and place, grows."""
    # Two requests of one person wait for each other here, so the limit holds.
    db.execute(select(User.id).where(User.id == user_id).with_for_update())
    lock_home(db, user_id)
    for item in items:
        key = key_of(item.name)
        same = select(PantryItem.user_id).where(
            is_ours(PantryItem.user_id, user_id),
            PantryItem.key == key,
            PantryItem.unit.is_not_distinct_from(item.unit),
            PantryItem.expires_on.is_not_distinct_from(item.expires_on),
            PantryItem.frozen == item.frozen,
        )
        # The eggs of someone else at home grow too. One's own come first.
        owner = db.scalar(same.order_by((PantryItem.user_id == user_id).desc()).limit(1))
        statement = insert(PantryItem).values(
            user_id=owner or user_id, key=key, **item.model_dump()
        )
        new, old = statement.excluded.quantity, PantryItem.quantity
        total = case(
            (new.is_not(None) & old.is_not(None), old + new), else_=func.coalesce(old, new)
        )
        db.execute(
            statement.on_conflict_do_update(
                index_elements=["user_id", "key", "unit", "expires_on", "frozen"],
                set_={"quantity": total},
            )
        )
    count = select(func.count()).select_from(PantryItem).where(PantryItem.user_id == user_id)
    if (db.scalar(count) or 0) > MOST_ITEMS:
        raise ApiError(409, "pantry_full", "This pantry holds too many different things.")


def find_item(db: Session, user_id: UUID, item_id: UUID) -> PantryItem:
    """Return an item of this home. That of another does not exist."""
    item = db.get(PantryItem, item_id)
    if item is None or not live_together(db, user_id, item.user_id):
        raise ApiError(404, "not_found", "This is not in the pantry.")
    return item


def change_item(db: Session, item: PantryItem, change: PantryChange) -> PantryItem:
    """Change the fields that were sent."""
    for name, value in change.model_dump(exclude_unset=True).items():
        setattr(item, name, value)
    item.key = key_of(item.name)
    if item.unit and item.quantity is None:
        raise ApiError(422, "invalid_request", "A unit needs a quantity.", fields=["quantity"])
    try:
        with db.begin_nested():
            db.flush()
    except IntegrityError as error:
        raise ApiError(409, "already_there", "The same thing is there already.") from error
    return item
