"""Shopping lists. Every function takes a person, and stays within their home."""

from collections.abc import Iterable
from uuid import UUID

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.core.errors import ApiError
from app.modules.homes.sharing import is_ours, live_together
from app.modules.household import pantry
from app.modules.household.schemas import NewPantryItem
from app.modules.planning.gathering import Line, make_lines
from app.modules.planning.models import ShoppingItem, ShoppingList
from app.modules.planning.plan import read_plan
from app.modules.planning.schemas import (
    Item,
    ItemChange,
    ListSummary,
    NewItem,
    PlanToBuy,
    Shopping,
)

MOST_LISTS = 50
MOST_ITEMS = 300


def create_list(db: Session, user_id: UUID, name: str) -> ShoppingList:
    """Start an empty list."""
    count = select(func.count()).select_from(ShoppingList).where(ShoppingList.user_id == user_id)
    if (db.scalar(count) or 0) >= MOST_LISTS:
        raise ApiError(409, "too_many_lists", "Delete a list before starting another.")
    shopping = ShoppingList(user_id=user_id, name=name)
    db.add(shopping)
    db.flush()
    return shopping


def create_from_plan(db: Session, user_id: UUID, wanted: PlanToBuy) -> ShoppingList:
    """Add up the meals that are cooked in a period."""
    meals = [
        (entry.servings, version)
        for entry, _, version in read_plan(db, user_id, wanted, by_cooking=True)
        if version is not None
    ]
    if not meals:
        raise ApiError(409, "nothing_planned", "No meal is planned on these days.")
    items = pantry.list_items(db, user_id) if wanted.use_pantry else []
    # What is past its date does not count, whatever state it is in.
    lines = make_lines(meals, [item for item in items if not pantry.is_past(item)])
    shopping = create_list(db, user_id, wanted.name or f"{wanted.start} to {wanted.end}")
    store_lines(db, shopping, lines)
    return shopping


def store_lines(db: Session, shopping: ShoppingList, lines: Iterable[Line]) -> None:
    """Write the lines into a list."""
    for line in lines:
        item = ShoppingItem(
            list_id=shopping.id, name=line.name, sources=line.sources, at_home=line.at_home
        )
        if line.amount:
            item.quantity, item.unit = line.amount.quantity, line.amount.unit
        db.add(item)
        # One by one: the identifiers keep the order of the lines.
        db.flush()


def list_lists(db: Session, user_id: UUID) -> list[ListSummary]:
    """Return the lists of a home, the latest first."""
    to_buy = ~ShoppingItem.bought & ShoppingItem.at_home.is_(None)
    rows = db.execute(
        select(
            ShoppingList.id,
            ShoppingList.name,
            ShoppingList.created_at,
            func.count().filter(to_buy).label("left"),
            func.count().filter(ShoppingItem.bought).label("bought"),
        )
        .outerjoin(ShoppingItem, ShoppingItem.list_id == ShoppingList.id)
        .where(is_ours(ShoppingList.user_id, user_id))
        .group_by(ShoppingList.id)
        .order_by(ShoppingList.id.desc())
    )
    return [ListSummary.model_validate(row) for row in rows]


def find_list(db: Session, user_id: UUID, list_id: UUID) -> ShoppingList:
    """Return a list of this home. That of another does not exist."""
    shopping = db.get(ShoppingList, list_id)
    if shopping is None or not live_together(db, user_id, shopping.user_id):
        raise ApiError(404, "not_found", "This list does not exist.")
    return shopping


def describe(db: Session, shopping: ShoppingList) -> Shopping:
    """Return a list with its lines."""
    items = db.scalars(
        select(ShoppingItem).where(ShoppingItem.list_id == shopping.id).order_by(ShoppingItem.id)
    )
    return Shopping(
        id=shopping.id,
        name=shopping.name,
        created_at=shopping.created_at,
        items=[Item.model_validate(item) for item in items],
    )


def add_item(db: Session, shopping: ShoppingList, item: NewItem) -> ShoppingItem:
    """Add a line by hand."""
    count = select(func.count()).select_from(ShoppingItem)
    if (db.scalar(count.where(ShoppingItem.list_id == shopping.id)) or 0) >= MOST_ITEMS:
        raise ApiError(409, "list_full", "This list has too many lines.")
    row = ShoppingItem(list_id=shopping.id, **item.model_dump())
    db.add(row)
    db.flush()
    db.refresh(row)
    return row


def find_item(db: Session, shopping: ShoppingList, item_id: UUID) -> ShoppingItem:
    """Return a line of this list."""
    item = db.get(ShoppingItem, item_id)
    if item is None or item.list_id != shopping.id:
        raise ApiError(404, "not_found", "This line does not exist.")
    return item


def change_item(db: Session, item: ShoppingItem, change: ItemChange) -> ShoppingItem:
    """Correct a line, or tick it."""
    for name, value in change.model_dump(exclude_unset=True).items():
        setattr(item, name, value)
    if item.unit and item.quantity is None:
        raise ApiError(422, "invalid_request", "A unit needs a quantity.", fields=["quantity"])
    db.flush()
    return item


def put_away(db: Session, shopping: ShoppingList) -> None:
    """Move what was bought to the pantry."""
    # Taken out first: a second press finds nothing.
    bought = db.execute(
        delete(ShoppingItem)
        .where(ShoppingItem.list_id == shopping.id, ShoppingItem.bought)
        .returning(ShoppingItem.name, ShoppingItem.quantity, ShoppingItem.unit)
    ).all()
    items = [
        NewPantryItem.model_construct(
            name=row.name[:60].strip(), quantity=row.quantity, unit=row.unit
        )
        for row in bought
    ]
    pantry.add_items(db, shopping.user_id, items)
