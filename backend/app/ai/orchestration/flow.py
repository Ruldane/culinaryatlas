"""The two requests, step by step."""

import logging
from dataclasses import dataclass
from typing import Any
from uuid import UUID

from app.ai.agents.compose import ADAPT, CREATE, compose
from app.ai.agents.discover import (
    UNDERSTAND,
    answer_with,
    describe_evidence,
    describe_recipe,
    find_evidence,
)
from app.ai.orchestration.job import Job
from app.ai.providers.base import ModelError
from app.ai.retrieval.search import Limits
from app.ai.safety import is_dangerous, notes_for
from app.ai.schemas.outputs import Understood
from app.ai.schemas.results import RunResult, Suggestion
from app.infrastructure.embeddings import Embedder
from app.modules.catalog.foods import FoodGroup
from app.modules.catalog.matching import LeftOut
from app.modules.catalog.models import Recipe, RecipeVersion
from app.modules.catalog.reading import describe_version
from app.modules.household.schemas import Preferences
from app.modules.studio.content import from_version

logger = logging.getLogger(__name__)

MOST_WORDS = 30


@dataclass(frozen=True)
class Request:
    """What the person asked, with what they confirmed about the household."""

    question: str
    earlier: list[str]
    preferences: Preferences
    servings: int | None = None
    appliance: str | None = None
    parent_version_id: UUID | None = None

    @property
    def left_out(self) -> LeftOut:
        """What the household never eats. Nothing in a request can bring it back."""
        saved = self.preferences
        return LeftOut(
            frozenset(FoodGroup(group) for group in saved.excluded_groups),
            frozenset(saved.excluded_foods),
        )


def _result(left_out: LeftOut, **values: Any) -> RunResult:  # noqa: ANN401
    return RunResult(
        left_out_groups=sorted(left_out.groups), left_out_foods=sorted(left_out.foods), **values
    )


def ask(job: Job, embedder: Embedder | None, request: Request) -> RunResult:
    """Answer with recipes of the atlas, or write a new one when it was clearly asked."""
    notes = notes_for(request.question, None)
    try:
        job.enter("understanding")
        data = {"request": request.question, "earlier_requests": request.earlier}
        wanted = job.ask(UNDERSTAND, data)
    except ModelError as error:
        return _search_only(job, embedder, request, None, error.code)
    left_out = request.left_out | LeftOut(
        frozenset(wanted.leave_out_groups), frozenset(_short(wanted.leave_out_foods))
    )
    if wanted.question_back:
        return _result(
            left_out, kind="question", written_by="ai", message=wanted.question_back, notes=notes
        )
    if wanted.intent == "other":
        return _result(left_out, kind="declined", written_by="site", fallback="other_topic")
    if wanted.intent == "create":
        return _create(job, embedder, request, wanted, left_out)
    return _find(job, embedder, request, wanted, left_out)


def _short(names: list[str]) -> list[str]:
    return [name.strip()[:60] for name in names if name.strip()][:MOST_WORDS]


def _find(
    job: Job, embedder: Embedder | None, request: Request, wanted: Understood, left_out: LeftOut
) -> RunResult:
    job.enter("searching")
    have = _short(wanted.ingredients)
    question = wanted.search or request.question
    with job.factory() as db:
        limits = Limits(left_out, wanted.max_minutes)
        found = find_evidence(db, embedder, question, have, limits)
        evidence = describe_evidence(db, found, have)
    common: dict[str, Any] = {
        "ingredients": have,
        "max_minutes": wanted.max_minutes,
        "notes": notes_for(request.question, None),
    }
    if not evidence:
        return _result(left_out, kind="nothing", written_by="site", **common)
    job.enter("writing")
    try:
        answer, picks = answer_with(job, request.question, evidence, found)
    except ModelError as error:
        return _search_only(job, embedder, request, wanted, error.code)
    if not picks and answer.enough:
        # It says that it found something, but names nothing that exists.
        return _search_only(job, embedder, request, wanted, "model_invalid")
    kind = "recipes" if picks else "nothing"
    return _result(
        left_out,
        kind=kind,
        written_by="ai",
        message=answer.message,
        suggestions=picks,
        enough=answer.enough,
        **common,
    )


def _search_only(
    job: Job,
    embedder: Embedder | None,
    request: Request,
    wanted: Understood | None,
    reason: str,
) -> RunResult:
    """Give what the search finds, and say that no model wrote anything."""
    job.enter("searching")
    left_out, have, longest = request.left_out, [], None
    question = request.question
    if wanted:
        left_out |= LeftOut(
            frozenset(wanted.leave_out_groups), frozenset(_short(wanted.leave_out_foods))
        )
        have, longest = _short(wanted.ingredients), wanted.max_minutes
        question = wanted.search or question
    with job.factory() as db:
        found = find_evidence(db, embedder, question, have, Limits(left_out, longest))
    return _result(
        left_out,
        kind="recipes" if found else "nothing",
        written_by="site",
        fallback=reason,
        suggestions=[Suggestion(recipe_id=recipe_id) for recipe_id in found[:5]],
        enough=False,
        ingredients=have,
        max_minutes=longest,
        notes=notes_for(request.question, None),
    )


def _create(
    job: Job, embedder: Embedder | None, request: Request, wanted: Understood, left_out: LeftOut
) -> RunResult:
    if is_dangerous(request.question) or is_dangerous(wanted.search):
        return _result(left_out, kind="declined", written_by="site", fallback="unsafe_topic")
    job.enter("searching")
    have = _short(wanted.ingredients)
    with job.factory() as db:
        limits = Limits(left_out, wanted.max_minutes)
        found = find_evidence(db, embedder, wanted.search, have, limits)[:3]
        examples = describe_evidence(db, found, [])
    data = {
        "request": request.question,
        "ingredients": have,
        "leave_out": _names(left_out),
        "max_minutes": wanted.max_minutes,
        "servings": wanted.servings or request.preferences.household_size,
        "appliances": [str(one) for one in request.preferences.appliances],
        "examples": examples,
    }
    try:
        written, draft, rules = compose(job, CREATE, data, left_out)
    except ModelError as error:
        if error.code == "unsafe_topic":
            return _result(left_out, kind="declined", written_by="site", fallback="unsafe_topic")
        return _search_only(job, embedder, request, wanted, error.code)
    return _result(
        rules,
        kind="recipe",
        written_by="ai",
        message=written.message,
        recipe=draft,
        ingredients=have,
        max_minutes=wanted.max_minutes,
        notes=notes_for(request.question, draft),
    )


def _names(left_out: LeftOut) -> list[str]:
    return [str(group) for group in sorted(left_out.groups)] + sorted(left_out.foods)


def adapt(job: Job, request: Request) -> RunResult:
    """Change a recipe for the person. The original is only read."""
    if is_dangerous(request.question):
        return _result(
            request.left_out, kind="declined", written_by="site", fallback="unsafe_topic"
        )
    with job.factory() as db:
        version = db.get(RecipeVersion, request.parent_version_id)
        if version is None:
            raise ModelError("recipe_gone")
        recipe = describe_version(db, db.get_one(Recipe, version.recipe_id), version)
        base = from_version(version)
    data = {
        "request": request.question,
        "recipe": describe_recipe(recipe),
        "servings": request.servings,
        "appliance": request.appliance,
        "leave_out": _names(request.left_out),
    }
    written, draft, rules = compose(job, ADAPT, data, request.left_out, base)
    words = f"{request.question} {request.appliance or ''}".lower().replace("_", " ")
    machine = bool(request.appliance) or any(
        name in words for name in ("fryer", "cooker", "microwave", "steamer", "oven", "grill")
    )
    return _result(
        rules,
        kind="recipe",
        written_by="ai",
        message=written.message,
        recipe=draft,
        changes=written.changes,
        notes=notes_for(request.question, draft, appliance=machine),
    )
