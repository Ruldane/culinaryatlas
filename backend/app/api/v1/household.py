"""The household of the signed-in person, and what it can cook now."""

from typing import Annotated

from fastapi import APIRouter, Query, Request
from pydantic import BaseModel, Field

from app.api.v1.dependencies import CurrentUser, Db, Limiter, client_address
from app.api.v1.token_access import RecipeReader
from app.modules.catalog.foods import FoodGroup, read_foods
from app.modules.catalog.matching import LeftOut, Match, find_matches
from app.modules.household.preferences import change_preferences, read_preferences
from app.modules.household.schemas import FoodName, Foods, Groups, Preferences, PreferencesChange

router = APIRouter(tags=["household"])


class Kitchen(BaseModel):
    """What is at hand, and what must be left out."""

    have: Annotated[list[FoodName], Field(min_length=1, max_length=30)]
    without_group: Groups = []
    without: Foods = []
    max_time: Annotated[int, Field(gt=0, le=100_000)] | None = None
    limit: Annotated[int, Field(ge=1, le=30)] = 12


class MatchList(BaseModel):
    """The best matches first."""

    items: list[Match]
    unknown: list[str] = Field(description="Ingredients that the lists do not know.")
    left_out_groups: list[FoodGroup] = Field(description="Asked now, or saved by the person.")
    left_out_foods: list[str]


@router.get("/me/preferences", operation_id="getPreferences")
def get_preferences(user: CurrentUser, db: Db) -> Preferences:
    """Return what the person confirmed about the household."""
    return read_preferences(db, user.id)


@router.patch("/me/preferences", operation_id="changePreferences")
def patch_preferences(body: PreferencesChange, user: CurrentUser, db: Db) -> Preferences:
    """Change what is left out, the appliances or the size of the household."""
    return change_preferences(db, user.id, body)


@router.get("/matches", operation_id="matchIngredients")
def match_ingredients(
    kitchen: Annotated[Kitchen, Query()],
    visitor: RecipeReader,
    request: Request,
    db: Db,
    limiter: Limiter,
) -> MatchList:
    """Find recipes for what is at hand. What a signed-in person leaves out always applies."""
    limiter.hit("match", client_address(request), limit=60, seconds=60)
    left_out = LeftOut(frozenset(kitchen.without_group), frozenset(kitchen.without))
    if visitor:
        saved = read_preferences(db, visitor.id)
        left_out |= LeftOut(frozenset(saved.excluded_groups), frozenset(saved.excluded_foods))
    return MatchList(
        items=find_matches(db, kitchen.have, left_out, kitchen.max_time, kitchen.limit),
        unknown=[item for item in kitchen.have if not read_foods(item).known],
        left_out_groups=sorted(left_out.groups),
        left_out_foods=sorted(left_out.foods),
    )
