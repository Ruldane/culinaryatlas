"""The cooking journal and the culinary passport of the signed-in person."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query

from app.api.v1.dependencies import CurrentUser, Db
from app.api.v1.token_access import HouseholdReader, HouseholdWriter
from app.modules.journal import passport, service
from app.modules.journal.models import CookedMeal
from app.modules.journal.schemas import (
    CookedMealChange,
    Journal,
    JournalEntry,
    NewCookedMeal,
    Passport,
)

router = APIRouter(prefix="/me", tags=["journal"])


def _own_entry(entry_id: UUID, user: CurrentUser, db: Db) -> CookedMeal:
    return service.find_meal(db, user.id, entry_id)


OwnEntry = Annotated[CookedMeal, Depends(_own_entry)]


@router.get("/journal", operation_id="getJournal")
def get_journal(
    user: HouseholdReader,
    db: Db,
    slug: Annotated[str | None, Query(max_length=200)] = None,
    before: UUID | None = None,
) -> Journal:
    """Return what the person cooked, the latest day first."""
    return service.read_journal(db, user.id, slug, before)


@router.post("/journal", operation_id="addCookedMeal", status_code=201)
def add_cooked_meal(body: NewCookedMeal, user: HouseholdWriter, db: Db) -> JournalEntry:
    """Write down a dish."""
    return service.add_meal(db, user.id, body)


@router.patch("/journal/{entry_id}", operation_id="changeCookedMeal")
def change_cooked_meal(body: CookedMealChange, entry: OwnEntry, db: Db) -> JournalEntry:
    """Correct a dish of the journal."""
    return service.change_meal(db, entry, body)


@router.delete("/journal/{entry_id}", operation_id="deleteCookedMeal", status_code=204)
def delete_cooked_meal(entry: OwnEntry, db: Db) -> None:
    """Take a dish out of the journal."""
    db.delete(entry)


@router.get("/passport", operation_id="getPassport")
def get_passport(user: HouseholdReader, db: Db) -> Passport:
    """Return the countries that the person has cooked, and where to go next."""
    return passport.read_passport(db, user.id)
