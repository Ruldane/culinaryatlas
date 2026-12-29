"""Words and a voice for a later day. Nobody opens them before, not even their author."""

from typing import Annotated, Any
from uuid import UUID

from fastapi import APIRouter, Depends, Request, Response

from app.api.v1.dependencies import CurrentUser, Db, Limiter, LinkSecret, Store, client_address
from app.api.v1.media import FILE, read_file
from app.api.v1.token_access import KitchenReader, KitchenWriter
from app.modules.capsules import service
from app.modules.capsules.models import Capsule
from app.modules.capsules.schemas import (
    CapsuleItem,
    Capsules,
    CapsuleSealed,
    HeldCapsule,
    NewCapsule,
)

router = APIRouter(tags=["capsules"])

SOUND: dict[int | str, dict[str, Any]] = {
    200: {"content": {"audio/webm": {"schema": {"type": "string", "format": "binary"}}}}
}


def _hold_link(request: Request, limiter: Limiter, secret: LinkSecret, db: Db) -> Capsule:
    limiter.hit("capsule", client_address(request), limit=60, seconds=60)
    return service.find_by_link(db, secret)


def _own(capsule_id: UUID, user: CurrentUser, db: Db) -> Capsule:
    return service.find_capsule(db, user.id, capsule_id)


HeldOne = Annotated[Capsule, Depends(_hold_link)]
OwnOne = Annotated[Capsule, Depends(_own)]


@router.get("/me/capsules", operation_id="listCapsules")
def list_capsules(user: KitchenReader, db: Db) -> Capsules:
    """Return the capsules of the person. The words are there from the opening day."""
    return Capsules(items=service.list_capsules(db, user.id))


@router.post("/me/capsules", operation_id="sealCapsule", status_code=201)
def seal_capsule(body: NewCapsule, user: KitchenWriter, db: Db) -> CapsuleSealed:
    """Close a capsule. The person sends its link themself."""
    return service.seal(db, user, body)


@router.put(
    "/me/capsules/{capsule_id}/voice",
    operation_id="addCapsuleVoice",
    openapi_extra={"requestBody": FILE},
)
def add_voice(
    capsule: OwnOne, content: Annotated[bytes, Depends(read_file)], db: Db, store: Store
) -> CapsuleItem:
    """Add a recording to a capsule that was just closed. Once."""
    return service.add_voice(db, store, capsule, content)


@router.get(
    "/me/capsules/{capsule_id}/voice",
    operation_id="hearCapsule",
    response_class=Response,
    responses=SOUND,
)
def hear_capsule(capsule: OwnOne, store: Store) -> Response:
    """Return the recording, from the opening day."""
    return _play(*service.read_voice(store, capsule))


@router.post("/me/capsules/{capsule_id}/link", operation_id="renewCapsuleLink")
def renew_link(capsule: OwnOne, db: Db) -> CapsuleSealed:
    """Give another link. The old one stops."""
    secret = service.renew_link(capsule)
    db.flush()
    return CapsuleSealed(capsule=service.describe(db, capsule), secret=secret)


@router.delete("/me/capsules/{capsule_id}", operation_id="deleteCapsule", status_code=204)
def delete_capsule(capsule: OwnOne, db: Db) -> None:
    """Forget a capsule and its voice, open or not."""
    service.delete_capsule(db, capsule)


@router.get("/capsules/held", operation_id="readCapsule")
def read_capsule(capsule: HeldOne, db: Db) -> HeldCapsule:
    """Read the capsule of the link: its day, then what it holds."""
    return service.read_held(db, capsule)


@router.get(
    "/capsules/held/voice",
    operation_id="hearHeldCapsule",
    response_class=Response,
    responses=SOUND,
)
def hear_held_capsule(capsule: HeldOne, store: Store) -> Response:
    """Return the recording to the holder of the link, from the opening day."""
    return _play(*service.read_voice(store, capsule))


def _play(content: bytes, kind: str) -> Response:
    headers = {"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff"}
    return Response(content, media_type=kind, headers=headers)
