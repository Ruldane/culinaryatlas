"""Ideas for the kitchen, made by rules."""

from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, Query, Request

from app.api.v1.dependencies import Db, Limiter, client_address
from app.api.v1.token_access import HouseholdReader, read_recipes
from app.modules.ideas.cousins import Cousins, find_cousins
from app.modules.ideas.purchase import NextBuys, find_next_buys
from app.modules.ideas.table import Table, TableAnswer, set_table
from app.modules.ideas.timeline import Dishes, Timeline, make_timeline
from app.modules.ideas.waste import WastePlan, plan_week

router = APIRouter(tags=["ideas"])
# Open to everyone. A program that shows a token must have the right one.
OPEN = [Depends(read_recipes)]


@router.get("/me/ideas/waste", operation_id="planAgainstWaste")
def plan_against_waste(
    user: HouseholdReader, db: Db, start: date, days: Annotated[int, Query(ge=1, le=14)] = 7
) -> WastePlan:
    """Propose meals that use first what expires first. Nothing enters the plan."""
    return plan_week(db, user.id, start, days)


@router.get("/me/ideas/next-buys", operation_id="findNextBuys")
def next_buys(user: HouseholdReader, db: Db) -> NextBuys:
    """Return the single foods that would open the most recipes."""
    return find_next_buys(db, user.id)


@router.post("/ideas/table", operation_id="setTable", dependencies=OPEN)
def table_for_everyone(body: Table, request: Request, db: Db, limiter: Limiter) -> TableAnswer:
    """Find dishes that every guest can eat. What the guests avoid is not stored."""
    limiter.hit("table", client_address(request), limit=60, seconds=60)
    return set_table(db, body)


@router.get("/ideas/timeline", operation_id="getTimeline", dependencies=OPEN)
def get_timeline(
    dishes: Annotated[Dishes, Query()], request: Request, db: Db, limiter: Limiter
) -> Timeline:
    """Order the steps of several dishes, so that they are ready together."""
    limiter.hit("timeline", client_address(request), limit=60, seconds=60)
    return make_timeline(db, dishes.slug)


@router.get("/recipes/{slug}/cousins", operation_id="getCousins", dependencies=OPEN)
def get_cousins(slug: str, request: Request, db: Db, limiter: Limiter) -> Cousins:
    """Return close dishes of other countries."""
    limiter.hit("cousins", client_address(request), limit=120, seconds=60)
    return find_cousins(db, slug)
