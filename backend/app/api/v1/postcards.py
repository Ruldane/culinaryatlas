"""Postcards. Whoever holds the link opens the card, without an account."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Request

from app.api.v1.dependencies import Db, Limiter, LinkSecret, client_address
from app.api.v1.token_access import KitchenReader, KitchenWriter
from app.modules.postcards import service
from app.modules.postcards.schemas import NewPostcard, OpenPostcard, PostcardCreated, Postcards

router = APIRouter(tags=["postcards"])


def _hold_link(request: Request, limiter: Limiter, secret: LinkSecret) -> str:
    limiter.hit("postcard", client_address(request), limit=60, seconds=60)
    return secret


HeldLink = Annotated[str, Depends(_hold_link)]


@router.get("/me/postcards", operation_id="listPostcards")
def list_postcards(user: KitchenReader, db: Db) -> Postcards:
    """Return the cards that the person wrote."""
    return Postcards(items=service.list_postcards(db, user.id))


@router.post("/me/postcards", operation_id="writePostcard", status_code=201)
def write_postcard(
    body: NewPostcard, user: KitchenWriter, db: Db, limiter: Limiter
) -> PostcardCreated:
    """Write a card. The person sends the link themself: the site writes to nobody."""
    limiter.hit("write_postcard", str(user.id), limit=30, seconds=24 * 3600)
    return service.write_postcard(db, user, body)


@router.delete("/me/postcards/{card_id}", operation_id="deletePostcard", status_code=204)
def delete_postcard(card_id: UUID, user: KitchenWriter, db: Db) -> None:
    """Take a card back. Its link stops."""
    db.delete(service.find_postcard(db, user.id, card_id))


@router.post("/postcards/open", operation_id="openPostcard")
def open_postcard(secret: HeldLink, db: Db) -> OpenPostcard:
    """Open a card. A button asks for it: mail programs visit links in advance."""
    return service.open_postcard(db, secret)


@router.post("/postcards/throw-away", operation_id="throwPostcardAway", status_code=204)
def throw_postcard_away(secret: HeldLink, db: Db) -> None:
    """Delete a card that one did not want."""
    db.delete(service.find_by_link(db, secret))
