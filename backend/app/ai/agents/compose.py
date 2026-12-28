"""Write a recipe, new or adapted, and refuse it until the rules of the site accept it."""

from typing import Any

from app.ai.orchestration.job import Job
from app.ai.providers.base import ModelError, Task
from app.ai.safety import is_dangerous, words_to_remove
from app.ai.schemas.outputs import WrittenRecipe
from app.core.errors import ApiError
from app.modules.catalog.matching import LeftOut
from app.modules.studio.content import DraftContent, complete

CREATE = Task("create", WrittenRecipe, max_tokens=16_000)
ADAPT = Task("adapt", WrittenRecipe, max_tokens=16_000)


def to_draft(written: WrittenRecipe, base: DraftContent | None = None) -> DraftContent:
    """Turn the answer into the words of a draft. An adaptation keeps the places of the dish."""
    values = written.model_dump(
        include={
            "title",
            "description",
            "servings",
            "prep_minutes",
            "cook_minutes",
            "total_minutes",
            "difficulty",
            "ingredients",
        }
    )
    values["steps"] = [
        {
            "instruction": step.instruction,
            "duration_seconds": step.minutes * 60 if step.minutes else None,
        }
        for step in written.steps
    ]
    if base:
        values["countries"] = base.countries
        values["terms"] = [term.model_dump() for term in base.terms]
    return DraftContent.model_validate(values)


def find_problems(
    draft: DraftContent, left_out: LeftOut, max_minutes: int | None, servings: int | None
) -> list[str]:
    """Return what prevents this recipe from being shown, in words that the model can act on."""
    problems: list[str] = []
    try:
        complete(draft, None)
    except ApiError as error:
        problems += [f"the field {name} is missing or wrong" for name in error.fields or []]
    lines = [f"{line.name} {line.note}".strip() for line in draft.ingredients]
    for text in lines + [step.instruction for step in draft.steps]:
        for found in left_out.found_in(text):
            problems.append(f"{found} must be left out, but this line has it: {text}")
    for words in words_to_remove(draft):
        problems.append(f"the text must not contain: {words}")
    if max_minutes and (draft.total_minutes or 0) > max_minutes:
        problems.append(f"the total time must be at most {max_minutes} minutes")
    if servings and draft.servings != servings:
        problems.append(f"the recipe must be for {servings} servings")
    return problems


def compose(
    job: Job,
    task: Task[WrittenRecipe],
    data: dict[str, Any],
    left_out: LeftOut,
    base: DraftContent | None = None,
) -> tuple[WrittenRecipe, DraftContent, LeftOut]:
    """Ask for a recipe, and once more with the list of its problems."""
    problems: list[str] = []
    for _ in range(2):
        job.enter("writing")
        written = job.ask(task, data)
        job.enter("checking")
        draft = to_draft(written, base)
        # What the person asked to leave out is added to the rules, and never removes one.
        rules = left_out | LeftOut(
            frozenset(written.leaves_out_groups), frozenset(written.leaves_out_foods)
        )
        text = " ".join([draft.title, *(step.instruction for step in draft.steps)])
        if is_dangerous(text):
            raise ModelError("unsafe_topic")
        problems = find_problems(draft, rules, data.get("max_minutes"), data.get("servings"))
        if not problems:
            return written, draft, rules
        data = data | {"previous": written.model_dump(mode="json"), "problems": problems}
    raise ModelError("recipe_refused")
