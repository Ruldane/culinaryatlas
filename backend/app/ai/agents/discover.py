"""Understand a request, find recipes, and answer with them only."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.orchestration.job import Job
from app.ai.providers.base import Task
from app.ai.retrieval.search import Limits, search
from app.ai.schemas.outputs import Answer, Understood
from app.ai.schemas.results import Suggestion
from app.infrastructure.embeddings import Embedder
from app.modules.catalog.matching import Kitchen, compare, find_matches
from app.modules.catalog.models import Recipe, RecipeVersion
from app.modules.catalog.reading import is_public
from app.modules.catalog.schemas import RecipeDetail

UNDERSTAND = Task("understand", Understood, max_tokens=4_000, effort="low")
ANSWER = Task("answer", Answer, max_tokens=8_000)
MOST_RECIPES = 8
SHOWN = 5
METHOD_LENGTH = 1200


def find_evidence(
    db: Session, embedder: Embedder | None, question: str, have: list[str], limits: Limits
) -> list[UUID]:
    """Return the recipes that may help: by ingredients first when the person named some."""
    by_kitchen: list[UUID] = []
    if have:
        matches = find_matches(db, have, limits.left_out, limits.max_time, MOST_RECIPES // 2)
        slugs = [match.recipe.slug for match in matches]
        rows = db.execute(select(Recipe.slug, Recipe.id).where(Recipe.slug.in_(slugs)))
        ids = {row.slug: row.id for row in rows}
        by_kitchen = [ids[match.recipe.slug] for match in matches]
    found = [one.recipe_id for one in search(db, embedder, question, limits, MOST_RECIPES)]
    return list(dict.fromkeys(by_kitchen + found))[:MOST_RECIPES]


def describe_evidence(
    db: Session, recipe_ids: list[UUID], have: list[str]
) -> list[dict[str, object]]:
    """Write what the model may know of each recipe. Its short name means nothing elsewhere."""
    rows = db.execute(
        select(Recipe, RecipeVersion)
        .join(RecipeVersion, RecipeVersion.id == Recipe.published_version_id)
        .where(Recipe.id.in_(recipe_ids), is_public())
    )
    known = {recipe.id: (recipe, version) for recipe, version in rows}
    evidence: list[dict[str, object]] = []
    for number, recipe_id in enumerate(recipe_ids, start=1):
        if recipe_id not in known:
            continue
        recipe, version = known[recipe_id]
        method = " ".join(step.instruction for step in version.steps)
        entry: dict[str, object] = {
            "id": f"R{number}",
            "title": version.title,
            "description": version.description,
            "countries": [country.name for country in version.countries],
            "kinds": [term.name for term in version.terms],
            "total_minutes": version.total_minutes,
            "servings": version.servings,
            "ingredients": [line.text for line in version.ingredients],
            "method": method[:METHOD_LENGTH],
        }
        if have:
            match = compare(Kitchen(have), recipe.slug, version)
            entry |= {"have": match.have, "missing": match.missing}
        evidence.append(entry)
    return evidence


def answer_with(
    job: Job, question: str, evidence: list[dict[str, object]], recipe_ids: list[UUID]
) -> tuple[Answer, list[Suggestion]]:
    """Ask for an answer, and keep only the recipes that really were found."""
    answer = job.ask(ANSWER, {"request": question, "recipes": evidence})
    names = {str(entry["id"]) for entry in evidence}
    picks = {
        pick.id: Suggestion(recipe_id=recipe_ids[int(pick.id[1:]) - 1], why=pick.why)
        for pick in reversed(answer.recipes)
        if pick.id in names
    }
    ordered = [pick.id for pick in answer.recipes if pick.id in picks]
    return answer, [picks[name] for name in dict.fromkeys(ordered)][:SHOWN]


def describe_recipe(recipe: RecipeDetail) -> dict[str, object]:
    """Write a whole recipe for the model."""
    names = ("title", "description", "servings", "prep_minutes", "cook_minutes", "total_minutes")
    values: dict[str, object] = {name: getattr(recipe, name) for name in names}
    values["ingredients"] = [line.text for line in recipe.ingredients]
    values["steps"] = [step.instruction for step in recipe.steps]
    return values
