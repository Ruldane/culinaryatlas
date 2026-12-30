"""Look for a dish that someone remembers. The model asks, the atlas answers when it can."""

from collections.abc import Callable
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.ai.providers.base import ModelError, Task
from app.ai.retrieval.search import Limits, search
from app.ai.runs.meter import Meter
from app.ai.safety import is_dangerous
from app.ai.schemas.outputs import MemoryCase
from app.core.links import has_link
from app.infrastructure.embeddings import Embedder
from app.infrastructure.orm import SessionFactory
from app.modules.catalog.models import Country, Recipe, RecipeVersion
from app.modules.catalog.reading import summarize

REMEMBER = Task("remember", MemoryCase, max_tokens=12_000)
# The first telling, then the answers. After that, more questions tire more than they help.
ROUNDS = 4
CLOSE_RECIPES = 12


def solve(
    factory: SessionFactory, embedder: Embedder | None, meter: Meter, question: dict[str, Any]
) -> dict[str, Any]:
    """Return the questions and the guesses, each checked."""
    clues = question["clues"]
    said = " ".join([question["memory"], *(clue["answer"] for clue in clues)])
    if is_dangerous(said):
        raise ModelError("unsafe_topic")
    with factory() as db:
        close = _find_close(db, embedder, said)
        codes = set(db.scalars(select(Country.code)))
    data: dict[str, Any] = {
        "memory": question["memory"],
        "clues": clues,
        "recipes": [_show(slug, version) for slug, version in close.items()],
        "last_round": question["round"] >= ROUNDS,
    }
    for _ in range(2):
        case = meter.ask(REMEMBER, data)
        problems = _find_problems(case, last_round=data["last_round"])
        if not problems:
            return _keep(case, close, codes)
        data = data | {"previous": case.model_dump(mode="json"), "problems": problems}
    raise ModelError("no_lead")


def _find_close(db: Session, embedder: Embedder | None, said: str) -> dict[str, RecipeVersion]:
    found = search(db, embedder, said[:1500], Limits(), limit=CLOSE_RECIPES)
    rows = db.execute(
        select(Recipe.id, Recipe.slug, RecipeVersion)
        .join(RecipeVersion, RecipeVersion.id == Recipe.published_version_id)
        .where(Recipe.id.in_([one.recipe_id for one in found]))
        .options(
            selectinload(RecipeVersion.countries),
            selectinload(RecipeVersion.ingredients),
            selectinload(RecipeVersion.photo),
        )
    )
    by_id = {recipe_id: (slug, version) for recipe_id, slug, version in rows}
    return dict(by_id[one.recipe_id] for one in found if one.recipe_id in by_id)


def _show(slug: str, version: RecipeVersion) -> dict[str, Any]:
    return {
        "id": slug,
        "title": version.title,
        "countries": [country.name for country in version.countries],
        "description": version.description[:300],
        "ingredients": [line.name for line in version.ingredients][:15],
    }


def _keep(case: MemoryCase, close: dict[str, RecipeVersion], codes: set[str]) -> dict[str, Any]:
    """Keep only recipes and countries that exist here. The model may have made one up."""
    guesses = []
    for guess in case.guesses:
        version = close.get(guess.recipe or "")
        recipe = summarize(guess.recipe or "", version).model_dump(mode="json") if version else None
        guesses.append(
            guess.model_dump(mode="json", exclude={"recipe", "country"})
            | {"recipe": recipe, "country": guess.country if guess.country in codes else None}
        )
    return {"message": case.message, "questions": case.questions, "guesses": guesses}


def _find_problems(case: MemoryCase, *, last_round: bool) -> list[str]:
    text = "\n".join(
        [case.message, *case.questions, *(f"{one.name} {one.why}" for one in case.guesses)]
    )
    checks: list[tuple[Callable[[], bool], str]] = [
        (lambda: has_link(text), "the text must not contain a link"),
        (lambda: is_dangerous(text), "the text must not describe a dangerous technique"),
        (lambda: last_round and bool(case.questions), "no more question can be asked"),
        (lambda: last_round and not case.guesses, "give your best guess now, even a faint one"),
        (lambda: not case.questions and not case.guesses, "ask a question or make a guess"),
    ]
    return [problem for found, problem in checks if found()]
