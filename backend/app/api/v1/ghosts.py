"""A recipe without its name. The answer stays on the server until the end."""

from fastapi import APIRouter

from app.api.v1.dependencies import Db, Limiter
from app.api.v1.token_access import KitchenReader, KitchenWriter
from app.modules.ghosts import service
from app.modules.ghosts.schemas import GhostPage, GhostView, GuessAnswer, NewGuess

router = APIRouter(prefix="/me/ghost", tags=["ghosts"])


@router.get("", operation_id="getGhost")
def get_ghost(user: KitchenReader, db: Db) -> GhostPage:
    """Return the ghost that waits for a name, and the score."""
    return service.read_page(db, user.id)


@router.post("", operation_id="meetGhost", status_code=201)
def meet_ghost(user: KitchenWriter, db: Db) -> GhostView:
    """Call a ghost: a recipe that the person has not met yet."""
    return service.meet_ghost(db, user)


@router.post("/clue", operation_id="askClue")
def ask_clue(user: KitchenWriter, db: Db) -> GhostView:
    """Show one more clue."""
    return service.ask_clue(db, user.id)


@router.post("/guess", operation_id="guessGhost")
def guess_ghost(body: NewGuess, user: KitchenWriter, db: Db, limiter: Limiter) -> GuessAnswer:
    """Say a name."""
    limiter.hit("guess_ghost", str(user.id), limit=30, seconds=60)
    return service.guess(db, user.id, body.title)


@router.post("/give-up", operation_id="releaseGhost")
def release_ghost(user: KitchenWriter, db: Db) -> GhostView:
    """Let it go. It says its name."""
    return service.give_up(db, user.id)
