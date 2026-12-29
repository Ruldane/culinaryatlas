"""Cook once, eat on several days."""

from uuid import UUID

from fastapi import APIRouter

from app.api.v1.dependencies import CurrentUser, Db
from app.api.v1.token_access import HouseholdReader, HouseholdWriter
from app.modules.batches import service
from app.modules.batches.schemas import BatchPlan, NewBatch
from app.modules.planning.schemas import MealPlan

router = APIRouter(prefix="/me/meal-plan/batches", tags=["planning"])


@router.post("/preview", operation_id="previewBatch")
def preview_batch(body: NewBatch, user: HouseholdReader, db: Db) -> BatchPlan:
    """Spread one cooking over the free days, without planning anything."""
    return service.preview(db, user.id, body)


@router.post("", operation_id="keepBatch", status_code=201)
def keep_batch(body: NewBatch, user: HouseholdWriter, db: Db) -> MealPlan:
    """Put the meals of one cooking in the plan."""
    return MealPlan(items=service.keep(db, user.id, body))


@router.delete("/{batch_id}", operation_id="removeBatch", status_code=204)
def remove_batch(batch_id: UUID, user: CurrentUser, db: Db) -> None:
    """Take all of them out."""
    service.remove(db, user.id, batch_id)
