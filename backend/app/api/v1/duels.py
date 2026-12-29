"""Two versions of one dish, and a vote among those who cooked both."""

from uuid import UUID

from fastapi import APIRouter

from app.api.v1.dependencies import CurrentUser, Db
from app.api.v1.token_access import KitchenReader, KitchenWriter
from app.modules.duels import service
from app.modules.duels.schemas import Duels, DuelView, NewDuel, NewVote

router = APIRouter(prefix="/duels", tags=["duels"])


@router.get("", operation_id="listDuels")
def list_duels(user: KitchenReader, db: Db) -> Duels:
    """List the duels. A score is hidden until the person votes."""
    return Duels(items=service.list_duels(db, user.id))


@router.post("", operation_id="startDuel", status_code=201)
def start_duel(body: NewDuel, user: KitchenWriter, db: Db) -> DuelView:
    """Put two public recipes face to face. Two dishes meet once."""
    return service.start_duel(db, user, body)


@router.post("/{duel_id}/vote", operation_id="voteInDuel")
def vote(duel_id: UUID, body: NewVote, user: KitchenWriter, db: Db) -> DuelView:
    """Choose the better dish. Both must be in the journal of the person."""
    return service.vote(db, user.id, duel_id, body.slug)


@router.delete("/{duel_id}", operation_id="withdrawDuel", status_code=204)
def withdraw_duel(duel_id: UUID, user: CurrentUser, db: Db) -> None:
    """Take a duel back, while nobody else has voted."""
    service.withdraw_duel(db, user.id, duel_id)
