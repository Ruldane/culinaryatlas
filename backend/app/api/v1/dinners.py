"""Dinners of two distant kitchens. The guest holds a link, and needs no account."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Request

from app.api.v1.dependencies import Db, Limiter, LinkSecret, client_address
from app.api.v1.token_access import KitchenReader, KitchenWriter
from app.modules.dinners import service
from app.modules.dinners.models import Dinner
from app.modules.dinners.schemas import (
    DinnerCreated,
    GuestProgress,
    Move,
    NewDinner,
    PlannedDinners,
    Progress,
    Room,
    SecretLink,
)

router = APIRouter(tags=["dinners"])


def _own_dinner(dinner_id: UUID, user: KitchenWriter, db: Db) -> Dinner:
    return service.find_dinner(db, user.id, dinner_id)


def _guest_dinner(secret: LinkSecret, request: Request, db: Db, limiter: Limiter) -> Dinner:
    # Two kitchens can share one address, and each one asks every few seconds.
    limiter.hit("dinner_guest", client_address(request), limit=120, seconds=60)
    return service.find_by_link(db, secret)


OwnDinner = Annotated[Dinner, Depends(_own_dinner)]
GuestDinner = Annotated[Dinner, Depends(_guest_dinner)]


@router.get("/me/dinners", operation_id="listDinners")
def list_dinners(user: KitchenReader, db: Db) -> PlannedDinners:
    """Return the dinners that the person planned."""
    return PlannedDinners(items=service.list_dinners(db, user.id))


@router.post("/me/dinners", operation_id="planDinner", status_code=201)
def plan_dinner(body: NewDinner, user: KitchenWriter, db: Db) -> DinnerCreated:
    """Plan a dinner. The person sends the link themself: the site writes to nobody."""
    return service.plan_dinner(db, user, body)


@router.get("/me/dinners/{dinner_id}", operation_id="getDinner")
def get_dinner(dinner_id: UUID, user: KitchenReader, db: Db) -> Room:
    """Return the dinner as both kitchens see it."""
    return service.describe_room(db, service.find_dinner(db, user.id, dinner_id), "host")


@router.delete("/me/dinners/{dinner_id}", operation_id="deleteDinner", status_code=204)
def delete_dinner(dinner: OwnDinner, db: Db) -> None:
    """Forget a dinner. Its link stops."""
    db.delete(dinner)


@router.post("/me/dinners/{dinner_id}/link", operation_id="renewDinnerLink")
def renew_dinner_link(dinner: OwnDinner) -> SecretLink:
    """Make another link. The old one stops."""
    return SecretLink(secret=service.renew_link(dinner))


@router.post("/me/dinners/{dinner_id}/move", operation_id="moveDinner")
def move_dinner(body: Move, dinner: OwnDinner, db: Db) -> Room:
    """Eat earlier or later, both together."""
    service.move_dinner(dinner, body.minutes)
    return service.describe_room(db, dinner, "host")


@router.post("/me/dinners/{dinner_id}/progress", operation_id="noteDinnerProgress")
def note_dinner_progress(body: Progress, dinner: OwnDinner, db: Db) -> Room:
    """Tell the other kitchen where the host is."""
    return service.note_host(db, dinner, body)


@router.get("/dinners/guest", operation_id="getGuestDinner")
def get_guest_dinner(dinner: GuestDinner, db: Db) -> Room:
    """Return the dinner that a link opens."""
    return service.describe_room(db, dinner, "guest")


@router.post("/dinners/guest/progress", operation_id="noteGuestProgress")
def note_guest_progress(body: GuestProgress, dinner: GuestDinner, db: Db) -> Room:
    """Tell the host where the guest is."""
    return service.note_guest(db, dinner, body)
