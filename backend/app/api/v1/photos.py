"""Read the foods of a photo. Nothing enters the pantry before the person confirms."""

from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, Response
from pydantic import BaseModel, ConfigDict, Field

from app.ai.photos import service
from app.api.v1.dependencies import AppSettings, CurrentUser, Db, Store
from app.api.v1.media import FILE, read_file
from app.api.v1.model_access import may_use_model
from app.core.errors import ApiError
from app.modules.catalog.schemas import Quantity

router = APIRouter(prefix="/assistant/ingredient-images", tags=["assistant"])


class FoundFood(BaseModel):
    """What a model believes it saw."""

    name: str
    quantity: Quantity | None
    unit: str | None
    sure: bool = Field(description="False: ask the person before anything else.")


class FoodPhoto(BaseModel):
    """A photo being read. Ask again until `status` is final."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    status: Literal["queued", "running", "succeeded", "failed"]
    foods: list[FoundFood]
    error: str | None


def check_access(user: CurrentUser, settings: AppSettings) -> None:
    """Refuse a person to whom no model is open."""
    if not may_use_model(settings, user):
        raise ApiError(409, "model_off", "No model reads photos for this account.")


@router.post(
    "",
    operation_id="readFoodPhoto",
    status_code=202,
    openapi_extra={"requestBody": FILE},
    dependencies=[Depends(check_access)],
)
def read_food_photo(
    user: CurrentUser, content: Annotated[bytes, Depends(read_file)], db: Db, store: Store
) -> FoodPhoto:
    """Receive a photo as the body of the request. It is deleted once it has been read."""
    return FoodPhoto.model_validate(service.receive(db, store, content, user.id))


@router.get("/{photo_id}", operation_id="getFoodPhoto")
def get_food_photo(photo_id: UUID, user: CurrentUser, db: Db, response: Response) -> FoodPhoto:
    """Return what was seen, for the person to correct."""
    response.headers["Cache-Control"] = "no-store"
    return FoodPhoto.model_validate(service.find_photo(db, photo_id, user.id))
