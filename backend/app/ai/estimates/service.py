"""Estimate the servings, the time, the difficulty and the kind of dish that are not said."""

import logging
from typing import Any
from uuid import UUID

from app.ai.providers.base import ModelError, Task
from app.ai.runs.meter import Meter
from app.ai.schemas.outputs import EstimatedFacts
from app.core.retry import TryLaterError
from app.infrastructure.orm import SessionFactory
from app.modules.catalog.estimates import ESTIMATE, find_missing
from app.modules.catalog.models import RecipeVersion
from app.modules.outbox.service import Handler

logger = logging.getLogger(__name__)

FACTS = Task("estimate", EstimatedFacts, max_tokens=4_000, effort="low")
BUDGET_DELAY_SECONDS = 3600


class EstimateWork:
    """Fills only what is empty, and marks it. What a recipe says never changes."""

    def __init__(self, factory: SessionFactory, meter: Meter) -> None:
        self._factory = factory
        self._meter = meter

    def handlers(self) -> dict[str, Handler]:
        """Return the work by kind."""
        return {ESTIMATE: self._estimate}

    def _estimate(self, payload: dict[str, Any]) -> None:
        version_id = UUID(payload["version_id"])
        with self._factory() as db:
            version = db.get(RecipeVersion, version_id)
            # The cook may have taken the recipe back in the meantime.
            if version is None or not find_missing(version):
                return
            data = _describe(version)
        try:
            facts = self._meter.ask(FACTS, data)
        except ModelError as error:
            if error.code == "budget_spent":
                raise TryLaterError(error.code, seconds=BUDGET_DELAY_SECONDS) from error
            # The page then leaves the line out. `manage estimate` asks again.
            logger.warning("No estimate for %s (%s)", version_id, error.code)
            return
        with self._factory.begin() as db:
            version = db.get(RecipeVersion, version_id, with_for_update=True)
            if version:
                _fill(version, facts)


def _describe(version: RecipeVersion) -> dict[str, Any]:
    known = ("servings", "prep_minutes", "cook_minutes", "total_minutes", "difficulty", "course")
    return {
        "title": version.title,
        "description": version.description,
        "known": {name: getattr(version, name) for name in known},
        "ingredients": [line.text for line in version.ingredients],
        "steps": [
            {
                "instruction": step.instruction,
                "minutes": round(step.duration_seconds / 60, 1) if step.duration_seconds else None,
            }
            for step in version.steps
        ],
    }


def _fill(version: RecipeVersion, facts: EstimatedFacts) -> None:
    missing = find_missing(version)
    if "servings" in missing:
        version.servings = facts.servings
    if "difficulty" in missing:
        version.difficulty = facts.difficulty
    if "course" in missing:
        version.course = facts.course
    if "time" in missing:
        version.prep_minutes = facts.prep_minutes or None
        version.cook_minutes = facts.cook_minutes or None
        version.total_minutes = max(facts.total_minutes, facts.prep_minutes + facts.cook_minutes)
    version.estimated = [*version.estimated, *missing]
