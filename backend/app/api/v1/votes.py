"""What do we eat? The people of a home vote."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends

from app.api.v1.dependencies import CurrentUser, Db
from app.api.v1.token_access import HouseholdReader, HouseholdWriter
from app.modules.votes import service
from app.modules.votes.models import HomeVote
from app.modules.votes.schemas import NewBallot, Vote, VoteQuestion, Votes

router = APIRouter(prefix="/me/home/votes", tags=["home"])


@router.get("", operation_id="listVotes")
def list_votes(user: HouseholdReader, db: Db) -> Votes:
    """Return the latest votes of the home. The counts are there once a vote is over."""
    return Votes(items=service.list_votes(db, user.id))


@router.post("", operation_id="startVote", status_code=201)
def start_vote(body: VoteQuestion, user: HouseholdWriter, db: Db) -> Vote:
    """Ask the home to choose. Without dishes, the site takes three."""
    return service.describe(db, service.start_vote(db, user.id, body), user.id)


@router.post("/{vote_id}/ballot", operation_id="castVote")
def cast_vote(vote_id: UUID, body: NewBallot, user: HouseholdWriter, db: Db) -> Vote:
    """Choose a dish, or another one while the vote is open."""
    vote = service.find_vote(db, user.id, vote_id)
    service.cast(db, user.id, vote, body.slug)
    return service.describe(db, vote, user.id)


def _own(vote_id: UUID, user: CurrentUser, db: Db) -> HomeVote:
    return service.find_vote(db, user.id, vote_id)


@router.delete("/{vote_id}", operation_id="stopVote", status_code=204)
def stop_vote(vote: Annotated[HomeVote, Depends(_own)], user: CurrentUser, db: Db) -> None:
    """Take the question back. For the one who asked."""
    service.stop_vote(db, user.id, vote)
