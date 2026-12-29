"""What the signed-in person has at home."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field

from app.api.v1.dependencies import AppSettings, CurrentUser, Db
from app.api.v1.model_access import may_use_model
from app.api.v1.token_access import HouseholdReader, HouseholdWriter
from app.core.config import Settings
from app.modules.accounts.models import User
from app.modules.catalog.foods import FoodGroup
from app.modules.catalog.matching import LeftOut, Match, find_matches
from app.modules.household import pantry
from app.modules.household.models import PantryItem
from app.modules.household.preferences import read_preferences
from app.modules.household.schemas import NewPantryItems, Pantry, PantryChange, PantryEntry

router = APIRouter(prefix="/me/pantry", tags=["household"])


class PantryMatches(BaseModel):
    """What can be cooked now, the best matches first."""

    items: list[Match]
    past_date: list[str] = Field(description="Not counted: the date written on them is over.")
    left_out_groups: list[FoodGroup]
    left_out_foods: list[str]


def _own_item(item_id: UUID, user: CurrentUser, db: Db) -> PantryItem:
    return pantry.find_item(db, user.id, item_id)


OwnItem = Annotated[PantryItem, Depends(_own_item)]


def _read(user: User, db: Db, settings: Settings) -> Pantry:
    items = pantry.list_items(db, user.id)
    return Pantry(
        items=[PantryEntry.model_validate(item) for item in items],
        reads_photos=may_use_model(settings, user),
    )


@router.get("/items", operation_id="listPantry")
def list_pantry(user: HouseholdReader, db: Db, settings: AppSettings) -> Pantry:
    """List what is at home."""
    return _read(user, db, settings)


@router.post("/items", operation_id="addToPantry", status_code=201)
def add_to_pantry(
    body: NewPantryItems, user: HouseholdWriter, db: Db, settings: AppSettings
) -> Pantry:
    """Add things, and return the whole pantry."""
    pantry.add_items(db, user.id, body.items)
    return _read(user, db, settings)


@router.patch("/items/{item_id}", operation_id="changePantryItem")
def change_pantry_item(body: PantryChange, item: OwnItem, db: Db) -> PantryEntry:
    """Correct a name, a quantity or a date."""
    return PantryEntry.model_validate(pantry.change_item(db, item, body))


@router.delete("/items/{item_id}", operation_id="removePantryItem", status_code=204)
def remove_pantry_item(item: OwnItem, db: Db) -> None:
    """Take something out: eaten, given or thrown away."""
    db.delete(item)


@router.get("/matches", operation_id="matchPantry")
def match_pantry(
    user: CurrentUser,
    db: Db,
    max_time: Annotated[int | None, Query(gt=0, le=100_000)] = None,
    limit: Annotated[int, Query(ge=1, le=30)] = 12,
) -> PantryMatches:
    """Find what to cook with the pantry. What the person leaves out always applies."""
    items = pantry.list_items(db, user.id)
    have = [item.name for item in items if not pantry.is_past(item)]
    saved = read_preferences(db, user.id)
    left_out = LeftOut(frozenset(saved.excluded_groups), frozenset(saved.excluded_foods))
    return PantryMatches(
        items=find_matches(db, have, left_out, max_time, limit) if have else [],
        past_date=[item.name for item in items if pantry.is_past(item)],
        left_out_groups=sorted(left_out.groups),
        left_out_foods=sorted(left_out.foods),
    )
