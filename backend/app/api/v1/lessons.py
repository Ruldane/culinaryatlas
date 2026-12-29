"""What the kitchen teaches. Open to everyone, like the recipes."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.api.v1.dependencies import Db
from app.api.v1.token_access import read_recipes
from app.modules.children import service as children
from app.modules.gestures.school import GestureList, Language, list_gestures

router = APIRouter(tags=["lessons"], dependencies=[Depends(read_recipes)])


@router.get("/gestures", operation_id="listGestures")
def get_gestures(language: Annotated[Language, Query()] = "en") -> GestureList:
    """Return the gestures of the kitchen, with the words that recipes use for them."""
    return GestureList(items=list(list_gestures(language)))


@router.get("/recipes/{slug}/little-chefs", operation_id="shareWithChild")
def get_little_chefs(slug: str, db: Db) -> children.LittleChefs:
    """Say for each step what a child can do by age, and what stays with the adult."""
    return children.share_recipe(db, slug)
