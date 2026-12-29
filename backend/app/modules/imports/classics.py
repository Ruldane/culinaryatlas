"""Load the classics of each country. They wait for an administrator, like any import.

A file names free pages to import, and has recipes that an AI wrote for this site. For those, the
article of the encyclopedia shows that the dish exists there, and leads to a free photo.
"""

import json
import logging
from pathlib import Path
from time import monotonic
from typing import Any

from pydantic import BaseModel, ConfigDict
from sqlalchemy import exists, func, select, text
from sqlalchemy.orm import Session

from app.infrastructure.orm import SessionFactory
from app.modules.catalog.content import RecipeContent
from app.modules.catalog.models import Origin, Recipe, RecipePhoto, RecipeVersion
from app.modules.catalog.publication import add_version, publish
from app.modules.catalog.quantities import write_quantity
from app.modules.imports.photos import PhotoFinder
from app.modules.imports.service import RUN, request_imports
from app.modules.imports.work import LOCK
from app.modules.outbox.service import Handler, enqueue
from app.modules.studio.content import DraftContent, complete, from_version
from app.modules.studio.service import create_draft, submit

logger = logging.getLogger(__name__)

FOLDER = Path(__file__).resolve().parents[2] / "classics"
SAMPLE_PHOTOS = Path(__file__).with_name("sample_photos.json")
WRITE, PHOTOS = "classics.write", "classics.photos"
# With the wait for another import, a run must end before the time limit of the worker.
LONGEST_RUN_SECONDS = 40.0


class Classic(RecipeContent):
    """A recipe written for this site, and the article that speaks of the dish."""

    wikipedia: str
    # False when the picture of the article shows something else than this dish.
    pictured: bool = True


class CountryClassics(BaseModel):
    """What one file holds."""

    model_config = ConfigDict(extra="forbid")

    country: str
    imports: list[str]
    recipes: list[Classic]


def read_country(code: str) -> CountryClassics:
    """Read the file of a country."""
    path = FOLDER / f"{code}.json"
    if not path.is_file():
        raise LookupError(f"there are no classics for {code}")
    return CountryClassics.model_validate_json(path.read_bytes())


def request_classics(db: Session, codes: list[str] | None) -> int:
    """Ask the worker for some countries, or for all. Return how many recipes it will write."""
    wanted = codes or sorted(path.stem for path in FOLDER.glob("*.json"))
    waiting: list[tuple[str, str]] = []
    for code in wanted:
        country = read_country(code)
        waiting += [(code, classic.title) for classic in country.recipes]
        if country.imports:
            request_imports(db, country.imports, code, admin_id=None)
    if waiting:
        enqueue(db, WRITE, {"waiting": waiting})
    return len(waiting)


def request_sample_photos(db: Session) -> int:
    """Ask for the photos of the sample recipes that have none."""
    articles = json.loads(SAMPLE_PHOTOS.read_text(encoding="utf-8"))
    has_photo = exists().where(RecipePhoto.version_id == Recipe.published_version_id)
    slugs = db.scalars(
        select(Recipe.slug)
        .join(RecipeVersion, RecipeVersion.id == Recipe.published_version_id)
        .where(Recipe.slug.in_(articles), Recipe.owner_id.is_(None), ~has_photo)
        .where(RecipeVersion.origin == Origin.AI)
        .order_by(Recipe.slug)
    )
    waiting = [(slug, articles[slug]) for slug in slugs]
    if waiting:
        enqueue(db, PHOTOS, {"waiting": waiting})
    return len(waiting)


def to_draft(classic: Classic) -> DraftContent:
    """Write a classic as the editor holds it, so that an administrator can correct it."""
    values = classic.model_dump(mode="json", exclude={"wikipedia", "pictured", "source", "photo"})
    lines = []
    for line in classic.ingredients:
        said = (line.text or "").partition(", ")[2]
        lines.append(
            {
                "quantity": write_quantity(line.quantity, line.quantity_max),
                "unit": line.unit,
                "name": line.name,
                "note": line.note or said,
                "section": line.section or "",
            }
        )
    return DraftContent.model_validate(values | {"ingredients": lines})


class ClassicsWork:
    """The part of the worker. It can stop and start again anywhere."""

    def __init__(self, factory: SessionFactory, photos: PhotoFinder) -> None:
        self._factory = factory
        self._photos = photos

    def handlers(self) -> dict[str, Handler]:
        """Return the work by kind."""
        return {
            WRITE: lambda payload: self._go_on(WRITE, payload, self._write),
            PHOTOS: lambda payload: self._go_on(PHOTOS, payload, self._add_photo),
        }

    def _go_on(self, kind: str, payload: dict[str, Any], do: Any) -> None:  # noqa: ANN401
        waiting = list(payload["waiting"])
        end = monotonic() + LONGEST_RUN_SECONDS
        with self._factory() as guard:
            # Never two requests at the same time to the same site: wait for the other import.
            guard.execute(text("SELECT pg_advisory_xact_lock(:key)"), {"key": LOCK})
            while waiting:
                do(*waiting.pop(0))
                if monotonic() >= end:
                    break
        with self._factory.begin() as db:
            if waiting:
                enqueue(db, kind, {"waiting": waiting})
            # An import that found the lock taken has given up: call it again.
            enqueue(db, RUN, {})

    def _write(self, code: str, title: str) -> None:
        classic = next(one for one in read_country(code).recipes if one.title == title)
        with self._factory.begin() as db:
            known = select(RecipeVersion).join(Recipe, Recipe.id == RecipeVersion.recipe_id)
            same = func.lower(RecipeVersion.title) == title.lower(), Recipe.owner_id.is_(None)
            versions = db.scalars(known.where(*same)).all()
            for version in versions:
                # Loaded before the files said what kind of dish it is. They know better than
                # an estimate.
                if classic.course and (version.course is None or "course" in version.estimated):
                    version.course = classic.course
                    version.estimated = [fact for fact in version.estimated if fact != "course"]
            if versions:
                return
        photo = None
        if classic.pictured:
            photo = self._photos.fetch_for_article(classic.wikipedia, title)
        with self._factory.begin() as db:
            content = to_draft(classic).model_copy(update={"photo": photo})
            submit(db, create_draft(db, None, content, origin=Origin.AI))

    def _add_photo(self, slug: str, article: str) -> None:
        with self._factory() as db:
            title = db.scalar(
                select(RecipeVersion.title)
                .join(Recipe, Recipe.published_version_id == RecipeVersion.id)
                .where(Recipe.slug == slug)
            )
        photo = self._photos.fetch_for_article(article, title) if title else None
        if photo is None:
            logger.info("No free photo for %s", slug)
            return
        with self._factory.begin() as db:
            recipe = db.scalars(select(Recipe).where(Recipe.slug == slug)).one()
            version = db.get_one(RecipeVersion, recipe.published_version_id)
            content = from_version(version).model_copy(update={"photo": photo})
            publish(db, recipe, add_version(db, recipe, complete(content, None), Origin.AI))
