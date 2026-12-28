"""Recipes to discover."""

from fastapi import APIRouter

from app.api.v1.dependencies import CurrentUser, Db
from app.modules.suggestions.service import Suggestions, suggest

router = APIRouter(tags=["household"])


@router.get("/me/suggestions", operation_id="listSuggestions")
def list_suggestions(user: CurrentUser, db: Db) -> Suggestions:
    """Suggest recipes, from what the person keeps only after an agreement in the preferences."""
    return suggest(db, user.id)
