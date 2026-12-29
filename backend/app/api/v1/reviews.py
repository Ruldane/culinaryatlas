"""Approval of the recipes, by administrators."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query

from app.api.v1.dependencies import Administrator, Db, require_administrator
from app.modules.catalog.models import RecipeVersion
from app.modules.catalog.reading import describe_version, find_author, summarize
from app.modules.moderation.models import Action, Target
from app.modules.moderation.service import record
from app.modules.moderation.targets import Found
from app.modules.studio import reviews
from app.modules.studio.models import RecipeDraft
from app.modules.studio.schemas import (
    Approval,
    HiddenList,
    HiddenRecipe,
    ManyApprovals,
    ManyApproved,
    Return,
    ReviewPage,
    Visibility,
    WaitingCountry,
    WaitingList,
    WaitingRecipe,
)

router = APIRouter(prefix="/admin", tags=["admin"], dependencies=[Depends(require_administrator)])


def _summarize(db: Db, draft: RecipeDraft, version: RecipeVersion) -> WaitingRecipe:
    return WaitingRecipe(
        id=draft.recipe_id,
        version_id=version.id,
        title=version.title,
        origin=version.origin,
        author=find_author(db, draft.recipe.owner_id),
        first_time=draft.recipe.published_at is None,
        submitted_at=draft.updated_at,
        card=summarize(draft.recipe.slug, version),
    )


@router.get("/reviews", operation_id="listReviews")
def list_reviews(
    db: Db, country: Annotated[str | None, Query(pattern="^[A-Z]{2}$")] = None
) -> WaitingList:
    """List the recipes that wait for a decision, of one country or of all."""
    total, countries = reviews.count_waiting(db)
    return WaitingList(
        items=[_summarize(db, *waiting) for waiting in reviews.list_waiting(db, country)],
        total=total,
        countries=[
            WaitingCountry(code=code, name=name, count=count) for code, name, count in countries
        ],
    )


@router.post("/reviews/approve", operation_id="approveRecipes")
def approve_many(body: ManyApprovals, admin: Administrator, db: Db) -> ManyApproved:
    """Publish several recipes that the administrator has seen, each named with its version."""
    left = reviews.approve_many(db, admin, [(one.id, one.version_id) for one in body.recipes])
    return ManyApproved(approved=len(body.recipes) - len(left), left=left)


@router.get("/reviews/{recipe_id}", operation_id="getReview")
def get_review(recipe_id: UUID, db: Db) -> ReviewPage:
    """Return a waiting recipe as readers would see it."""
    draft, version = reviews.find_waiting(db, recipe_id)
    recipe = describe_version(db, draft.recipe, version)
    return ReviewPage(**_summarize(db, draft, version).model_dump(), recipe=recipe)


@router.post("/reviews/{recipe_id}/approve", operation_id="approveRecipe", status_code=204)
def approve(recipe_id: UUID, body: Approval, admin: Administrator, db: Db) -> None:
    """Publish the waiting version."""
    reviews.approve(db, admin, recipe_id, body.version_id)


@router.post("/reviews/{recipe_id}/return", operation_id="returnRecipe", status_code=204)
def send_back(recipe_id: UUID, body: Return, admin: Administrator, db: Db) -> None:
    """Send the recipe back to its cook, with the reason."""
    reviews.send_back(db, admin, recipe_id, body.version_id, body.note)


@router.get("/recipes/hidden", operation_id="listHiddenRecipes")
def list_hidden(db: Db) -> HiddenList:
    """List the recipes that an administrator has hidden."""
    return HiddenList(
        items=[
            HiddenRecipe(slug=recipe.slug, title=version.title, hidden_at=recipe.retracted_at)
            for recipe, version in reviews.list_hidden(db)
        ]
    )


@router.post("/recipes/{slug}/visibility", operation_id="changeVisibility", status_code=204)
def change_visibility(slug: str, body: Visibility, admin: Administrator, db: Db) -> None:
    """Hide a published recipe from everyone at once, or show it again."""
    recipe = reviews.change_visibility(db, admin, slug, body.visible, body.note)
    if recipe:
        title = db.get_one(RecipeVersion, recipe.published_version_id).title
        action = Action.UNDONE if body.visible else Action.HIDDEN
        found = Found(recipe.id, recipe.owner_id, title)
        record(db, admin, action, Target.RECIPE, found, body.note)
