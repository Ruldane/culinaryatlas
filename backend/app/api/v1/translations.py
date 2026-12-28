"""Translations of the published recipes."""

from typing import Annotated, Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.ai.schemas.outputs import TranslatedRecipe
from app.ai.translation import service
from app.ai.translation.models import RecipeTranslation
from app.api.v1.dependencies import AppSettings, CurrentUser, Db, Limiter, Visitor
from app.api.v1.model_access import may_use_model
from app.core.errors import ApiError
from app.modules.catalog.models import RecipeVersion

router = APIRouter(prefix="/recipes/{slug}/translations/{language}", tags=["catalog"])
Language = Literal["en", "fr"]


class Translation(BaseModel):
    """What a model wrote. The original always stays the reference."""

    status: Literal["none", "queued", "running", "succeeded", "failed"]
    error: str | None = None
    content: TranslatedRecipe | None = None
    may_ask: bool = Field(description="True: this person can ask for the translation.")


def _find_version(slug: str, db: Db) -> RecipeVersion:
    return service.find_version(db, slug)


PublicVersion = Annotated[RecipeVersion, Depends(_find_version)]


def _show(row: RecipeTranslation | None, *, may_ask: bool) -> Translation:
    if row is None:
        return Translation(status="none", may_ask=may_ask)
    return Translation.model_validate(
        {"status": row.status, "error": row.error, "content": row.content, "may_ask": may_ask}
    )


@router.get("", operation_id="getTranslation")
def get_translation(
    language: Language, version: PublicVersion, db: Db, visitor: Visitor, settings: AppSettings
) -> Translation:
    """Return the translation of the recipe as it is today."""
    may_ask = may_use_model(settings, visitor) and version.language != language
    return _show(service.find_translation(db, version, language), may_ask=may_ask)


@router.post("", operation_id="requestTranslation", status_code=202)
def request_translation(
    language: Language,
    version: PublicVersion,
    user: CurrentUser,
    db: Db,
    settings: AppSettings,
    limiter: Limiter,
) -> Translation:
    """Ask for a translation. It is made once, for everyone."""
    if not may_use_model(settings, user):
        raise ApiError(409, "model_off", "No model translates for this account.")
    limiter.hit("translation", str(user.id), limit=20, seconds=3600)
    return _show(service.request_translation(db, version, language), may_ask=True)
