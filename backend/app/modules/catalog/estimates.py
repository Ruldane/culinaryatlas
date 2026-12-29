"""The facts that a recipe does not say, and that the worker lets an AI estimate."""

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.modules.catalog.content import Fact
from app.modules.catalog.models import RecipeVersion
from app.modules.outbox.service import enqueue

ESTIMATE = "recipe.estimate"

_COLUMNS: dict[Fact, str] = {
    "servings": "servings",
    "time": "total_minutes",
    "difficulty": "difficulty",
    "course": "course",
}


def find_missing(version: RecipeVersion) -> list[Fact]:
    """Return what the page of this recipe could not show."""
    return [fact for fact, column in _COLUMNS.items() if getattr(version, column) is None]


def ask_for_estimates(db: Session, version: RecipeVersion) -> None:
    """Ask the worker once, only when something is missing."""
    if find_missing(version):
        enqueue(db, ESTIMATE, {"version_id": str(version.id)})


def ask_for_all_estimates(db: Session) -> int:
    """Ask for every recipe where something is missing. Return how many."""
    empty = or_(*(getattr(RecipeVersion, column).is_(None) for column in _COLUMNS.values()))
    versions = db.scalars(select(RecipeVersion).where(empty).order_by(RecipeVersion.id)).all()
    for version in versions:
        ask_for_estimates(db, version)
    return len(versions)
