"""The time machine: public, and made of dates with their sources."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, Request

from app.api.v1.dependencies import Db, Limiter, client_address
from app.api.v1.token_access import read_recipes
from app.modules.timetravel import service
from app.modules.timetravel.history import FIRST_YEAR, LAST_YEAR
from app.modules.timetravel.schemas import CountryThen, RecipeHistory, WorldPast


def _limit(request: Request, limiter: Limiter) -> None:
    limiter.hit("time", client_address(request), limit=240, seconds=60)


router = APIRouter(tags=["time"], dependencies=[Depends(read_recipes), Depends(_limit)])


@router.get("/time", operation_id="getWorldPast")
def get_world(db: Db) -> WorldPast:
    """Return what the map needs to show any year."""
    return service.read_world(db)


@router.get("/countries/{code}/time", operation_id="getCountryPast")
def get_country(
    code: str, db: Db, year: Annotated[int, Query(ge=FIRST_YEAR, le=LAST_YEAR)]
) -> CountryThen:
    """Return what a country of today could cook in a year, as far as the sources say."""
    return service.read_country(db, code, year)


@router.get("/recipes/{slug}/time", operation_id="getRecipeHistory")
def get_recipe(slug: str, db: Db) -> RecipeHistory:
    """Return which foods of a dish came from elsewhere, and when."""
    return service.read_recipe(db, slug)
