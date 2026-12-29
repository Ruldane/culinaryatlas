"""The till receipt: read its photo, then put away what the person confirmed."""

from datetime import date
from typing import Annotated, Any, Literal, Self
from uuid import UUID

from fastapi import APIRouter, Depends, Response
from pydantic import BaseModel, Field

from app.ai.photos import service
from app.ai.photos.models import PantryPhoto, PhotoKind
from app.api.v1.dependencies import CurrentUser, Db, Store
from app.api.v1.media import FILE, read_file
from app.api.v1.photos import check_access
from app.api.v1.token_access import HouseholdWriter
from app.modules.catalog.schemas import Quantity
from app.modules.shops.receipts import PutAway, Receipt, put_receipt_away

router = APIRouter()


class SeenLine(BaseModel):
    """What a model believes it read."""

    name: str
    product: str
    packs: int
    quantity: Quantity | None = Field(description="What one pack holds.")
    unit: str | None
    price: str | None = Field(description="Paid for the whole line, with its cents.")
    loose: bool
    sure: bool = Field(description="False: ask the person before anything else.")


class ReceiptPhoto(BaseModel):
    """A receipt being read. Ask again until `status` is final."""

    id: UUID
    status: Literal["queued", "running", "succeeded", "failed"]
    lines: list[SeenLine]
    shop: str
    day: date | None
    currency: str | None
    error: str | None

    @classmethod
    def of(cls, photo: PantryPhoto) -> Self:
        """Describe a photo."""
        top: dict[str, Any] = photo.receipt or {"shop": "", "day": None, "currency": None}
        values = {"id": photo.id, "status": photo.status, "error": photo.error}
        return cls.model_validate(values | {"lines": photo.foods} | top)


@router.post(
    "/assistant/receipt-images",
    operation_id="readReceiptPhoto",
    tags=["assistant"],
    status_code=202,
    openapi_extra={"requestBody": FILE},
    dependencies=[Depends(check_access)],
)
def read_receipt_photo(
    user: CurrentUser, content: Annotated[bytes, Depends(read_file)], db: Db, store: Store
) -> ReceiptPhoto:
    """Receive a photo as the body of the request. It is deleted once it has been read."""
    return ReceiptPhoto.of(service.receive(db, store, content, user.id, PhotoKind.RECEIPT))


@router.get(
    "/assistant/receipt-images/{photo_id}", operation_id="getReceiptPhoto", tags=["assistant"]
)
def get_receipt_photo(
    photo_id: UUID, user: CurrentUser, db: Db, response: Response
) -> ReceiptPhoto:
    """Return what was read, for the person to correct."""
    response.headers["Cache-Control"] = "no-store"
    return ReceiptPhoto.of(service.find_photo(db, photo_id, user.id, PhotoKind.RECEIPT))


@router.post("/me/receipts", operation_id="keepReceipt", tags=["shops"], status_code=201)
def keep_receipt(body: Receipt, user: HouseholdWriter, db: Db) -> PutAway:
    """Fill the pantry with the confirmed lines, and note what they cost."""
    return put_receipt_away(db, user.id, body)
