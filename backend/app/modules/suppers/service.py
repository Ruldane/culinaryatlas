"""Open a restaurant for one evening, and take the bookings."""

from datetime import UTC, datetime, timedelta
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.core.errors import ApiError
from app.modules.accounts.models import Profile, User
from app.modules.accounts.secrets import hash_token, new_token
from app.modules.catalog.models import Recipe, RecipeVersion
from app.modules.catalog.reading import find_public, is_public, summarize
from app.modules.notifications.models import Kind
from app.modules.notifications.service import notify
from app.modules.suppers.models import Supper, SupperBooking, SupperDish
from app.modules.suppers.schemas import (
    Booking,
    Menu,
    MenuLine,
    NewBooking,
    NewSupper,
    SupperCreated,
    SupperItem,
)

MOST_SUPPERS = 10
FURTHEST = timedelta(days=180)


def open_supper(db: Session, user: User, wanted: NewSupper) -> SupperCreated:
    """Keep the menu and return the link of the restaurant."""
    now = datetime.now(UTC)
    if not now < wanted.opens_at <= now + FURTHEST:
        raise ApiError(
            422, "invalid_request", "Choose an evening of the next months.", fields=["opens_at"]
        )
    # Locked, so that two requests together cannot pass the limit.
    db.get_one(User, user.id, with_for_update={"of": User})
    count = select(func.count()).where(Supper.user_id == user.id)
    if (db.scalar(count) or 0) >= MOST_SUPPERS:
        raise ApiError(409, "too_many_suppers", "Close an old restaurant first.")
    recipes = [find_public(db, dish.slug)[0] for dish in wanted.dishes]
    secret = new_token()
    supper = Supper(
        user_id=user.id,
        link_hash=hash_token(secret),
        name=wanted.name,
        opens_at=wanted.opens_at,
        seats=wanted.seats,
        coin=wanted.coin,
    )
    db.add(supper)
    db.flush()
    db.add_all(
        SupperDish(supper_id=supper.id, position=position, recipe_id=recipe.id, price=dish.price)
        for position, (recipe, dish) in enumerate(zip(recipes, wanted.dishes, strict=True))
    )
    db.flush()
    return SupperCreated(supper=describe(db, supper), secret=secret)


def list_suppers(db: Session, user_id: UUID) -> list[SupperItem]:
    """Return the restaurants of a person."""
    rows = db.scalars(
        select(Supper)
        .where(Supper.user_id == user_id)
        .order_by(Supper.opens_at.desc(), Supper.id.desc())
    )
    return [describe(db, supper) for supper in rows.all()]


def find_supper(db: Session, user_id: UUID, supper_id: UUID) -> Supper:
    """Return a restaurant of its host."""
    supper = db.get(Supper, supper_id)
    if supper is None or supper.user_id != user_id:
        raise ApiError(404, "not_found", "This restaurant does not exist.")
    return supper


def renew_link(supper: Supper) -> str:
    """Give another secret. The old link stops at once."""
    secret = new_token()
    supper.link_hash = hash_token(secret)
    return secret


def find_by_link(db: Session, secret: str) -> Supper:
    """Return the restaurant that a link opens. Locked: two tables can be asked together."""
    supper = db.scalar(
        select(Supper)
        .join(User, User.id == Supper.user_id)
        .where(Supper.link_hash == hash_token(secret), User.status == "active")
        .with_for_update(of=Supper)
    )
    if supper is None:
        raise ApiError(404, "not_found", "This link does not open a restaurant.")
    return supper


def book(db: Session, supper: Supper, wanted: NewBooking) -> Menu:
    """Keep a table, when there is room."""
    menu = read_menu(db, supper)
    if supper.opens_at <= datetime.now(UTC):
        raise ApiError(409, "kitchen_closed", "The evening has started.")
    if wanted.guests > menu.seats_left:
        raise ApiError(409, "restaurant_full", "There is not enough room.")
    db.add(SupperBooking(supper_id=supper.id, **wanted.model_dump()))
    notify(db, supper.user_id, Kind.BOOKING)
    db.flush()
    return read_menu(db, supper)


def cancel_booking(db: Session, supper: Supper, booking_id: UUID) -> None:
    """Free a table."""
    booking = db.get(SupperBooking, booking_id)
    if booking is None or booking.supper_id != supper.id:
        raise ApiError(404, "not_found", "This booking does not exist.")
    db.delete(booking)


def describe(db: Session, supper: Supper) -> SupperItem:
    """Return a restaurant with its bookings, for the host only."""
    rows = db.scalars(
        select(SupperBooking).where(SupperBooking.supper_id == supper.id).order_by(SupperBooking.id)
    )
    return SupperItem(
        **read_menu(db, supper).model_dump(),
        id=supper.id,
        seats=supper.seats,
        bookings=[Booking.model_validate(row, from_attributes=True) for row in rows],
    )


def read_menu(db: Session, supper: Supper) -> Menu:
    """Return what the holder of the link reads. A dish that left the site leaves the menu."""
    dishes = db.execute(
        select(SupperDish.price, Recipe.slug, RecipeVersion)
        .join(Recipe, Recipe.id == SupperDish.recipe_id)
        .join(RecipeVersion, RecipeVersion.id == Recipe.published_version_id)
        .where(SupperDish.supper_id == supper.id, is_public())
        .order_by(SupperDish.position)
        .options(selectinload(RecipeVersion.countries), selectinload(RecipeVersion.photo))
    )
    taken = db.scalar(
        select(func.coalesce(func.sum(SupperBooking.guests), 0)).where(
            SupperBooking.supper_id == supper.id
        )
    )
    left = supper.seats - (taken or 0)
    host = db.scalar(select(Profile.display_name).where(Profile.user_id == supper.user_id))
    return Menu.model_validate(
        {
            "name": supper.name,
            "host": host or "",
            "opens_at": supper.opens_at,
            "coin": supper.coin,
            "dishes": [
                MenuLine(recipe=summarize(slug, version), price=price)
                for price, slug, version in dishes
            ],
            "seats_left": left,
            "can_book": left > 0 and supper.opens_at > datetime.now(UTC),
        }
    )
