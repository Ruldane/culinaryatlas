"""What may be printed. The only place that opens a recipe or a photo to a book."""

from dataclasses import dataclass, field
from datetime import date
from typing import Any
from uuid import UUID

from sqlalchemy import exists, or_, select
from sqlalchemy.orm import Session

from app.ai.orchestration.models import RunStatus
from app.ai.schemas.outputs import TranslatedRecipe
from app.ai.translation.models import RecipeTranslation
from app.core.errors import ApiError
from app.infrastructure.paper import Language
from app.infrastructure.storage import FileStore
from app.modules.books.schemas import BookRecipe
from app.modules.catalog.models import Recipe, RecipeSource, RecipeVersion
from app.modules.catalog.reading import describe_version, is_public
from app.modules.catalog.schemas import PhotoCredit, RecipeDetail
from app.modules.homes.sharing import people_of
from app.modules.journal.models import CookedMeal
from app.modules.media.models import MediaAsset
from app.modules.media.service import read_copy
from app.modules.studio.models import RecipeDraft
from app.modules.studio.preview import preview_draft

MOST_NOTES = 6


@dataclass(frozen=True)
class Note:
    """What the journal says of one day."""

    day: date
    text: str


@dataclass(frozen=True)
class Page:
    """Everything that the pages of one recipe show."""

    recipe: RecipeDetail
    translated: bool = False
    photo: bytes | None = None
    notes: list[Note] = field(default_factory=list)


def find_printable(db: Session, user_id: UUID, ids: list[UUID]) -> dict[UUID, BookRecipe]:
    """Return the recipes that this person may print, in the order they were asked.

    Theirs, even before publication; those of their home and of the site; and those whose
    license allows a copy. The recipe of another cook stays on the site.
    """
    people = people_of(db, user_id)
    public = (
        select(Recipe.id, Recipe.slug, Recipe.owner_id, RecipeVersion.title)
        .join(RecipeVersion, RecipeVersion.id == Recipe.published_version_id)
        .where(
            Recipe.id.in_(ids),
            is_public(),
            or_(
                Recipe.owner_id.is_(None),
                Recipe.owner_id.in_(people),
                exists().where(RecipeSource.version_id == RecipeVersion.id),
            ),
        )
    )
    found = {
        row.id: BookRecipe(slug=row.slug, title=row.title, mine=row.owner_id == user_id)
        for row in db.execute(public)
    }
    drafts = (
        select(RecipeDraft)
        .join(RecipeDraft.recipe)
        .where(Recipe.id.in_(ids), Recipe.owner_id == user_id)
    )
    for draft in db.scalars(drafts):
        title = str(draft.content.get("title") or "").strip()
        if draft.recipe_id not in found and title and draft.content.get("steps"):
            found[draft.recipe_id] = BookRecipe(slug=draft.recipe.slug, title=title, mine=True)
    return {one: found[one] for one in ids if one in found}


def read_pages(
    db: Session,
    store: FileStore,
    user_id: UUID,
    ids: list[UUID],
    language: Language,
    with_notes: bool,
) -> list[Page]:
    """Return the pages of a book, in order."""
    people = people_of(db, user_id)
    notes = _read_notes(db, user_id, ids) if with_notes else {}
    pages = []
    for recipe_id in find_printable(db, user_id, ids):
        recipe, translated = _read_recipe(db, recipe_id, language)
        photo = _read_photo(db, store, recipe.photo, people)
        pages.append(Page(recipe, translated, photo, notes.get(recipe_id, [])))
    return pages


def _read_recipe(db: Session, recipe_id: UUID, language: Language) -> tuple[RecipeDetail, bool]:
    recipe = db.get_one(Recipe, recipe_id)
    if recipe.published_version_id is None or recipe.retracted_at is not None:
        return preview_draft(db, db.get_one(RecipeDraft, recipe_id)), False
    version = db.get_one(RecipeVersion, recipe.published_version_id)
    detail = describe_version(db, recipe, version)
    # Only what a reader already asked for: printing never starts a paid work.
    known = db.get(RecipeTranslation, (version.id, language))
    if version.language == language or known is None or known.status != RunStatus.SUCCEEDED:
        return detail, False
    return _translate(detail, known.content or {}), True


def _translate(detail: RecipeDetail, content: dict[str, Any]) -> RecipeDetail:
    """Put the translated words in the place of the others. The lines are the same ones."""
    words = TranslatedRecipe.model_validate(content)
    lines = [
        # Without a quantity, the whole line was translated.
        line.model_copy(update={"section": new.section or None, "name": new.name, "note": new.note})
        if line.quantity is not None
        else line.model_copy(update={"section": new.section or None, "text": new.name})
        for line, new in zip(detail.ingredients, words.ingredients, strict=True)
    ]
    steps = [
        step.model_copy(update={"instruction": new})
        for step, new in zip(detail.steps, words.steps, strict=True)
    ]
    changes = {"title": words.title, "description": words.description}
    return detail.model_copy(update=changes | {"ingredients": lines, "steps": steps})


def _read_photo(
    db: Session, store: FileStore, photo: PhotoCredit | None, people: list[UUID]
) -> bytes | None:
    asset = db.get(MediaAsset, photo.media_id) if photo else None
    if photo is None or asset is None:
        return None
    if photo.rights != "licensed" and asset.owner_id not in people:
        return None
    try:
        return read_copy(store, asset, "medium")
    except ApiError:
        # Still in preparation: the page is printed without it.
        return None


def _read_notes(db: Session, user_id: UUID, ids: list[UUID]) -> dict[UUID, list[Note]]:
    query = (
        select(CookedMeal)
        .where(CookedMeal.user_id == user_id, CookedMeal.recipe_id.in_(ids), CookedMeal.note != "")
        .order_by(CookedMeal.cooked_on.desc(), CookedMeal.id.desc())
    )
    notes: dict[UUID, list[Note]] = {}
    for meal in db.scalars(query):
        if meal.recipe_id is None:
            continue
        mine = notes.setdefault(meal.recipe_id, [])
        if len(mine) < MOST_NOTES:
            mine.insert(0, Note(meal.cooked_on, meal.note))
    return notes
