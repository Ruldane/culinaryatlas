"""The studio, where cooks write their recipes."""

from uuid import UUID

from fastapi import APIRouter

from app.api.v1.dependencies import CurrentUser, Db, Limiter
from app.modules.catalog.schemas import RecipeDetail
from app.modules.studio import service
from app.modules.studio.models import RecipeDraft
from app.modules.studio.preview import preview_draft
from app.modules.studio.schemas import (
    Draft,
    DraftSave,
    NewDraft,
    OwnRecipe,
    OwnRecipeList,
    Submission,
)

router = APIRouter(prefix="/studio/recipes", tags=["studio"])


def _summarize(draft: RecipeDraft) -> OwnRecipe:
    recipe = draft.recipe
    visible = recipe.published_version_id is not None and recipe.retracted_at is None
    return OwnRecipe(
        id=draft.recipe_id,
        title=draft.content["title"],
        status=draft.status,
        slug=recipe.slug if visible else None,
        withdrawn=recipe.retracted_at is not None,
        updated_at=draft.updated_at,
    )


def _describe(draft: RecipeDraft) -> Draft:
    return Draft.model_validate(
        _summarize(draft).model_dump()
        | {
            "revision": draft.revision,
            "note": draft.note,
            "origin": draft.origin,
            "content": draft.content,
        }
    )


@router.get("", operation_id="listOwnRecipes")
def list_own_recipes(user: CurrentUser, db: Db) -> OwnRecipeList:
    """List the recipes of the signed-in cook."""
    return OwnRecipeList(items=[_summarize(draft) for draft in service.list_drafts(db, user)])


@router.post("", operation_id="startRecipe", status_code=201)
def start_recipe(body: NewDraft, user: CurrentUser, db: Db, limiter: Limiter) -> Draft:
    """Start an empty recipe, or open the draft of a published one."""
    if body.slug is not None:
        return _describe(service.open_published(db, user, body.slug))
    limiter.hit("draft", str(user.id), limit=60, seconds=3600)
    return _describe(service.create_draft(db, user.id))


@router.get("/{recipe_id}", operation_id="getDraft")
def get_draft(recipe_id: UUID, user: CurrentUser, db: Db) -> Draft:
    """Return the words being written."""
    return _describe(service.find_draft(db, user, recipe_id))


@router.patch("/{recipe_id}", operation_id="saveDraft")
def save_draft(recipe_id: UUID, body: DraftSave, user: CurrentUser, db: Db) -> Draft:
    """Replace the words being written. Readers see nothing of it."""
    draft = service.find_draft(db, user, recipe_id)
    service.save_draft(db, user, draft, body.content, body.revision)
    return _describe(draft)


@router.get("/{recipe_id}/preview", operation_id="previewDraft")
def preview(recipe_id: UUID, user: CurrentUser, db: Db) -> RecipeDetail:
    """Return the draft as a page would show it, even incomplete."""
    return preview_draft(db, service.find_draft(db, user, recipe_id))


@router.post("/{recipe_id}/submit", operation_id="submitDraft")
def submit(recipe_id: UUID, _: Submission, user: CurrentUser, db: Db) -> Draft:
    """Send the recipe for approval. `fields` names what is missing."""
    draft = service.find_draft(db, user, recipe_id)
    service.submit(db, draft)
    return _describe(draft)


@router.post("/{recipe_id}/withdraw", operation_id="withdrawDraft")
def withdraw(recipe_id: UUID, user: CurrentUser, db: Db) -> Draft:
    """Take the recipe back from the queue."""
    draft = service.find_draft(db, user, recipe_id)
    service.withdraw(db, draft)
    return _describe(draft)


@router.delete("/{recipe_id}", operation_id="deleteRecipe", status_code=204)
def delete(recipe_id: UUID, user: CurrentUser, db: Db) -> None:
    """Delete the recipe for good, even when it is published."""
    service.delete_recipe(db, service.find_draft(db, user, recipe_id))
