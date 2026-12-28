"""Ask for a translation once, and serve it to everyone."""

import logging
from typing import Any
from uuid import UUID

from sqlalchemy import select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.ai.orchestration.meter import Meter
from app.ai.orchestration.models import RunStatus
from app.ai.providers.base import ModelError, Task
from app.ai.schemas.outputs import TranslatedRecipe
from app.ai.translation.checks import describe, is_faithful
from app.ai.translation.models import RecipeTranslation
from app.core.errors import ApiError
from app.infrastructure.orm import SessionFactory
from app.modules.catalog.models import Recipe, RecipeVersion
from app.modules.catalog.reading import is_public
from app.modules.outbox.service import Handler, enqueue

logger = logging.getLogger(__name__)

WRITE = "recipe.translate"
TRANSLATE = Task("translate", TranslatedRecipe, max_tokens=16_000, effort="low")
LANGUAGES = {"en": "English", "fr": "French"}


def find_version(db: Session, slug: str) -> RecipeVersion:
    """Return the published version of a recipe."""
    version = db.scalar(
        select(RecipeVersion)
        .join(Recipe, Recipe.published_version_id == RecipeVersion.id)
        .where(Recipe.slug == slug, is_public())
    )
    if version is None:
        raise ApiError(404, "not_found", "This recipe does not exist.")
    return version


def find_translation(
    db: Session, version: RecipeVersion, language: str
) -> RecipeTranslation | None:
    """Return the translation of this version, whatever its state."""
    return db.get(RecipeTranslation, (version.id, language))


def request_translation(db: Session, version: RecipeVersion, language: str) -> RecipeTranslation:
    """Ask the worker once. A translation that failed can be asked again."""
    if version.language == language:
        raise ApiError(409, "same_language", "The recipe is already in this language.")
    statement = insert(RecipeTranslation).values(version_id=version.id, language=language)
    asked = db.scalar(
        statement.on_conflict_do_update(
            index_elements=["version_id", "language"],
            set_={"status": RunStatus.QUEUED, "error": None},
            where=RecipeTranslation.status == RunStatus.FAILED,
        ).returning(RecipeTranslation.version_id)
    )
    if asked:
        enqueue(db, WRITE, {"version_id": str(version.id), "language": language})
    return db.get_one(RecipeTranslation, (version.id, language), populate_existing=True)


class TranslationWork:
    """Never raises after the text was sent: a second attempt would be paid a second time."""

    def __init__(self, factory: SessionFactory, meter: Meter) -> None:
        self._factory = factory
        self._meter = meter

    def handlers(self) -> dict[str, Handler]:
        """Return the work by kind."""
        return {WRITE: self._write}

    def _write(self, payload: dict[str, Any]) -> None:
        version_id, language = UUID(payload["version_id"]), str(payload["language"])
        version = self._claim(version_id, language)
        if version is None:
            return
        try:
            data = {"language": LANGUAGES[language]} | describe(version)
            written = self._meter.ask(TRANSLATE, data)
        except ModelError as error:
            values: dict[str, Any] = {"status": RunStatus.FAILED, "error": error.code}
        except Exception as error:
            logger.error("A translation failed (%s)", type(error).__name__)
            values = {"status": RunStatus.FAILED, "error": "interrupted"}
        else:
            values = {"status": RunStatus.SUCCEEDED, "content": written.model_dump()}
            if not is_faithful(version, written):
                values = {"status": RunStatus.FAILED, "error": "not_faithful"}
        with self._factory.begin() as db:
            db.execute(
                update(RecipeTranslation)
                .where(
                    RecipeTranslation.version_id == version_id,
                    RecipeTranslation.language == language,
                )
                .values(**values)
            )

    def _claim(self, version_id: UUID, language: str) -> RecipeVersion | None:
        with self._factory.begin() as db:
            row = db.get(RecipeTranslation, (version_id, language), with_for_update=True)
            if row and row.status == RunStatus.RUNNING:
                row.status, row.error = RunStatus.FAILED, "interrupted"
            if row is None or row.status != RunStatus.QUEUED:
                return None
            row.status = RunStatus.RUNNING
            version = db.get_one(RecipeVersion, version_id)
            describe(version)  # Reads the lines before the session closes.
            return version
