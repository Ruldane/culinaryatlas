"""Restaurants for one evening. Whoever holds the link reads the menu and books."""

from typing import Annotated, Any
from uuid import UUID

from fastapi import APIRouter, Depends, Request, Response

from app.api.v1.dependencies import CurrentUser, Db, Limiter, LinkSecret, client_address
from app.api.v1.token_access import KitchenReader, KitchenWriter
from app.modules.suppers import service
from app.modules.suppers.models import Supper
from app.modules.suppers.printing import draw_bills, draw_menu
from app.modules.suppers.schemas import (
    Menu,
    NewBooking,
    NewSupper,
    PrintOrder,
    SupperCreated,
    Suppers,
)

router = APIRouter(tags=["restaurants"])

PDF_FILE = {"schema": {"type": "string", "format": "binary"}}
PDF: dict[int | str, dict[str, Any]] = {200: {"content": {"application/pdf": PDF_FILE}}}


def _hold_link(request: Request, limiter: Limiter, secret: LinkSecret, db: Db) -> Supper:
    limiter.hit("supper", client_address(request), limit=60, seconds=60)
    return service.find_by_link(db, secret)


HeldSupper = Annotated[Supper, Depends(_hold_link)]


def _own(supper_id: UUID, user: CurrentUser, db: Db) -> Supper:
    return service.find_supper(db, user.id, supper_id)


OwnSupper = Annotated[Supper, Depends(_own)]


@router.get("/me/restaurants", operation_id="listRestaurants")
def list_restaurants(user: KitchenReader, db: Db) -> Suppers:
    """Return the restaurants of the person, with the bookings."""
    return Suppers(items=service.list_suppers(db, user.id))


@router.post("/me/restaurants", operation_id="openRestaurant", status_code=201)
def open_restaurant(
    body: NewSupper, user: KitchenWriter, db: Db, limiter: Limiter
) -> SupperCreated:
    """Open a restaurant for one evening. The person sends the link themself."""
    limiter.hit("open_restaurant", str(user.id), limit=20, seconds=24 * 3600)
    return service.open_supper(db, user, body)


@router.post("/me/restaurants/{supper_id}/link", operation_id="renewRestaurantLink")
def renew_link(supper: OwnSupper, db: Db) -> SupperCreated:
    """Give another link. The old one stops, the bookings stay."""
    secret = service.renew_link(supper)
    db.flush()
    return SupperCreated(supper=service.describe(db, supper), secret=secret)


@router.delete("/me/restaurants/{supper_id}", operation_id="closeRestaurant", status_code=204)
def close_restaurant(supper: OwnSupper, db: Db) -> None:
    """Forget a restaurant and its bookings."""
    db.delete(supper)


@router.delete(
    "/me/restaurants/{supper_id}/bookings/{booking_id}",
    operation_id="cancelBooking",
    status_code=204,
)
def cancel_booking(booking_id: UUID, supper: OwnSupper, db: Db) -> None:
    """Free a table."""
    service.cancel_booking(db, supper, booking_id)


@router.post(
    "/me/restaurants/{supper_id}/menu",
    operation_id="printMenu",
    response_class=Response,
    responses=PDF,
)
def print_menu(body: PrintOrder, supper: OwnSupper, db: Db, limiter: Limiter) -> Response:
    """Return the menu as a PDF."""
    limiter.hit("restaurant-pdf", str(supper.user_id), limit=20, seconds=60)
    return _send("menu", draw_menu(service.read_menu(db, supper), body.language, body.timezone))


@router.post(
    "/me/restaurants/{supper_id}/bills",
    operation_id="printBills",
    response_class=Response,
    responses=PDF,
)
def print_bills(body: PrintOrder, supper: OwnSupper, db: Db, limiter: Limiter) -> Response:
    """Return one playful bill for each table."""
    limiter.hit("restaurant-pdf", str(supper.user_id), limit=20, seconds=60)
    item = service.describe(db, supper)
    return _send("bills", draw_bills(item, item.bookings, body.language))


@router.get("/restaurants/held", operation_id="readMenu")
def read_menu(supper: HeldSupper, db: Db) -> Menu:
    """Read the menu of the link. The other guests are not named."""
    return service.read_menu(db, supper)


@router.post("/restaurants/held/bookings", operation_id="bookTable", status_code=201)
def book_table(
    body: NewBooking, supper: HeldSupper, db: Db, request: Request, limiter: Limiter
) -> Menu:
    """Book a table without an account."""
    limiter.hit("book_table", client_address(request), limit=10, seconds=3600)
    return service.book(db, supper, body)


def _send(name: str, content: bytes) -> Response:
    return Response(
        content,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{name}.pdf"',
            "Cache-Control": "no-store",
        },
    )
