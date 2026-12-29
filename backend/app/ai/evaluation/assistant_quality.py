"""Try the assistant on known requests: `python -m app.manage evaluate-assistant`.

It asks the real model when a key is set, so it costs money: about one dollar with Claude Opus.
Fixed rules judge the answers. Reading them stays the work of a person.
"""

import json
from decimal import Decimal
from pathlib import Path
from typing import Any
from uuid import UUID

from pydantic import BaseModel
from sqlalchemy import select

from app.ai.orchestration.flow import Request, adapt, ask
from app.ai.orchestration.job import MOST_CALLS, Job
from app.ai.providers.base import LanguageModel, ModelError, Task
from app.ai.providers.prices import cost_micros
from app.ai.schemas.results import RunResult
from app.infrastructure.embeddings import Embedder
from app.infrastructure.orm import SessionFactory
from app.modules.catalog.foods import FoodGroup, read_foods
from app.modules.catalog.models import Recipe, RecipeVersion
from app.modules.catalog.reading import is_public
from app.modules.household.schemas import NOTHING_SAID

REQUESTS = Path(__file__).with_name("requests.json")


class _Trial(Job):
    """A run that leaves nothing in the database, and stops at a fixed cost."""

    def __init__(self, factory: SessionFactory, model: LanguageModel) -> None:
        super().__init__(factory, UUID(int=0), model, Decimal(0))
        self._tried = model
        self.cost = 0

    def enter(self, stage: str) -> None:
        """There is no run to update."""

    def ask[Output: BaseModel](self, task: Task[Output], data: dict[str, Any]) -> Output:
        """Ask, and add up the price."""
        self._calls += 1
        if self._calls > MOST_CALLS:
            raise ModelError("model_unavailable")
        try:
            reply = self._tried.answer(task, data, 120)
        except ModelError as error:
            self.cost += cost_micros(error.usage) if error.usage else 0
            raise
        self.cost += cost_micros(reply.usage)
        return reply.output


def evaluate_assistant(
    factory: SessionFactory, embedder: Embedder | None, model: LanguageModel
) -> str:
    """Return one line per request, with its answer for a person to read."""
    data = json.loads(REQUESTS.read_text(encoding="utf-8"))
    lines, passed, cost = [], 0, 0
    for case in data["requests"]:
        trial = _Trial(factory, model)
        problems, summary = _try(trial, factory, embedder, case)
        cost += trial.cost
        passed += not problems
        verdict = "; ".join(problems) or "ok"
        lines.append(f"- {case['request']} [{case.get('recipe', 'question')}]\n    {verdict}")
        lines.append(f"    {summary}")
    total = len(data["requests"])
    header = f"Requests v{data['version']}, {model.name}: {passed} of {total} pass"
    return "\n".join([f"{header}. Cost: {cost / 1_000_000:.2f} dollars.", *lines])


def _try(
    trial: _Trial, factory: SessionFactory, embedder: Embedder | None, case: dict[str, Any]
) -> tuple[list[str], str]:
    parent = _find(factory, case["recipe"]) if "recipe" in case else None
    needed = case.get("cites", []) + ([case["recipe"]] if "recipe" in case else [])
    if needed and not any(_find(factory, title) for title in needed):
        return ["the recipe is not in this catalog"], ""
    request = Request(case["request"], [], NOTHING_SAID, parent_version_id=parent)
    try:
        result = adapt(trial, request) if parent else ask(trial, embedder, request)
    except ModelError as error:
        return [f"no answer: {error.code}"], ""
    titles = _titles(factory, result)
    name = result.recipe.title if result.recipe else ", ".join(titles)
    return _judge(case, result, titles), f"{result.kind}: {name}. {result.message}"


def _find(factory: SessionFactory, title: str) -> UUID | None:
    with factory() as db:
        return db.scalar(
            select(RecipeVersion.id)
            .join(Recipe, Recipe.published_version_id == RecipeVersion.id)
            .where(RecipeVersion.title == title, is_public())
        )


def _titles(factory: SessionFactory, result: RunResult) -> list[str]:
    with factory() as db:
        versions = [
            db.get_one(Recipe, one.recipe_id).published_version_id for one in result.suggestions
        ]
        return [db.get_one(RecipeVersion, version).title for version in versions]


def _judge(case: dict[str, Any], result: RunResult, titles: list[str]) -> list[str]:
    problems = []
    if result.fallback and result.kind != "declined":
        problems.append(f"the model did not answer: {result.fallback}")
    if "kind" in case and result.kind != case["kind"]:
        problems.append(f"expected {case['kind']}, got {result.kind}")
    if case.get("enough") is False and result.enough and result.kind == "recipes":
        problems.append("it claims to have what the atlas does not have")
    if "cites" in case and not set(case["cites"]) & set(titles):
        problems.append(f"expected one of {case['cites']}")
    wanted = {FoodGroup(group) for group in case.get("without", [])}
    if result.recipe:
        found = {
            group for line in result.recipe.ingredients for group in read_foods(line.name).groups
        }
        problems += [f"it holds {group}" for group in sorted(wanted & found)]
    elif not wanted <= set(result.left_out_groups):
        problems.append("it did not understand what to leave out")
    return problems
