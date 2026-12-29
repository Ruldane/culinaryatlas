"""Help that a model gives outside a conversation. The answer comes later: ask again for it."""

from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, Response
from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from app.ai.kitchen import service
from app.ai.kitchen.models import KitchenRequest
from app.ai.schemas.results import Note
from app.api.v1.assistant import SavedRecipe
from app.api.v1.dependencies import AppSettings, CurrentUser, Db, Limiter, Store
from app.api.v1.media import FILE, read_file
from app.api.v1.model_access import may_use_model
from app.api.v1.token_access import AssistantUser, HouseholdWriter
from app.core.errors import ApiError
from app.modules.studio.content import DraftContent

router = APIRouter(prefix="/assistant", tags=["assistant"])


def _words(minimum: int, maximum: int) -> StringConstraints:
    return StringConstraints(
        strip_whitespace=True, min_length=minimum, max_length=maximum, pattern=r"^[^\x00]*$"
    )


class Story(BaseModel):
    """A recipe as the cook tells it."""

    model_config = ConfigDict(extra="forbid")

    story: Annotated[str, _words(20, 6000)]


class Trouble(BaseModel):
    """What goes wrong, and where."""

    model_config = ConfigDict(extra="forbid")

    slug: Annotated[str, Field(max_length=200)]
    step: Annotated[int, Field(ge=1, le=60)]
    problem: Annotated[str, _words(3, 500)]


class KeptRecipeAnswer(BaseModel):
    """The recipe of the person, put in order, and what to check."""

    recipe: DraftContent
    doubts: list[str]
    original: str
    notes: list[Note]


class RescueAnswer(BaseModel):
    """What to do now. With `throw_away`, nothing else matters."""

    throw_away: bool
    message: str
    now: list[str]
    next_time: str
    notes: list[Note]


class KitchenHelp(BaseModel):
    """A request being answered. Ask again until `status` is final."""

    id: UUID
    kind: Literal["photo", "story", "rescue"]
    status: Literal["queued", "running", "succeeded", "failed"]
    error: str | None
    kept: KeptRecipeAnswer | None
    rescue: RescueAnswer | None
    saved_recipe_id: UUID | None


def _describe(request: KitchenRequest) -> KitchenHelp:
    done = request.status == "succeeded"
    is_rescue = request.kind == "rescue"
    return KitchenHelp.model_validate(
        {
            "id": request.id,
            "kind": request.kind,
            "status": request.status,
            "error": request.error,
            "kept": request.result if done and not is_rescue else None,
            "rescue": request.result if done and is_rescue else None,
            "saved_recipe_id": request.saved_recipe_id,
        }
    )


def _check_access(user: AssistantUser, settings: AppSettings, limiter: Limiter) -> None:
    if not may_use_model(settings, user):
        raise ApiError(409, "model_off", "No model answers for this account.")
    limiter.hit("assistant", str(user.id), limit=30, seconds=3600)


MODEL = [Depends(_check_access)]


@router.post(
    "/family-recipes",
    operation_id="readRecipeCard",
    status_code=202,
    openapi_extra={"requestBody": FILE},
    dependencies=MODEL,
)
def read_recipe_card(
    user: CurrentUser, content: Annotated[bytes, Depends(read_file)], db: Db, store: Store
) -> KitchenHelp:
    """Receive the photo of a written recipe. It is deleted once it has been read."""
    return _describe(service.receive_card(db, store, content, user.id))


@router.post("/told-recipes", operation_id="tellRecipe", status_code=202, dependencies=MODEL)
def tell_recipe(body: Story, user: AssistantUser, db: Db) -> KitchenHelp:
    """Receive a recipe as it was told."""
    return _describe(service.receive_story(db, body.story, user.id))


@router.post("/rescues", operation_id="askRescue", status_code=202, dependencies=MODEL)
def ask_rescue(body: Trouble, user: AssistantUser, db: Db) -> KitchenHelp:
    """Ask what to do with a dish that goes wrong."""
    return _describe(service.ask_rescue(db, user.id, body.slug, body.step, body.problem))


@router.get("/kitchen-help/{request_id}", operation_id="getKitchenHelp")
def get_kitchen_help(
    request_id: UUID, user: AssistantUser, db: Db, response: Response
) -> KitchenHelp:
    """Return a request and its answer."""
    response.headers["Cache-Control"] = "no-store"
    return _describe(service.find_help(db, user.id, request_id))


@router.post("/kitchen-help/{request_id}/save", operation_id="saveKeptRecipe")
def save_kept_recipe(request_id: UUID, user: HouseholdWriter, db: Db) -> SavedRecipe:
    """Copy the recipe to the studio, as a private draft."""
    request = service.find_help(db, user.id, request_id, lock=True)
    return SavedRecipe(recipe_id=service.save_recipe(db, request))
