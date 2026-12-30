"""Ask the model, and keep only what the rules of the site accept."""

import re
from typing import Any

from app.ai.providers.base import ModelError, Task
from app.ai.runs.meter import Meter
from app.ai.safety import is_dangerous, notes_for
from app.ai.schemas.outputs import KeptRecipe, RescuePlan
from app.core.links import has_link
from app.modules.catalog.matching import LeftOut
from app.modules.media.images import render_copies
from app.modules.studio.content import DraftContent

READ_CARD = Task("read_card", KeptRecipe, max_tokens=16_000)
LISTEN = Task("listen", KeptRecipe, max_tokens=16_000)
RESCUE = Task("rescue", RescuePlan, max_tokens=8_000)

# No advice brings such food back. The site says so itself, without a model.
_SPOILED = re.compile(
    r"\b(mou?ld(y)?|slim(e|y)|rott(en|ing)|rancid|spoil(ed|t)|gone off|went off|bad smell"
    r"|smells? (bad|off|strange|weird|funny|sour|rotten)|(left|sat|stood|forgot\w*) .{0,40}"
    r"(overnight|all night|all day|since yesterday|for hours|\d+ hours)|out of the fridge"
    r"|moisi\w*|pourri\w*|avari\w*|gluant\w*|sent (mauvais|bizarre|le pourri)"
    r"|toute la (nuit|journ[ée]e)|depuis hier|hors du (frigo|r[ée]frig[ée]rateur))",
    re.IGNORECASE,
)


def is_spoiled(problem: str) -> bool:
    """Tell whether the words describe food that nobody should eat."""
    return bool(_SPOILED.search(problem))


def read_card(meter: Meter, content: bytes) -> dict[str, Any]:
    """Copy a photographed recipe. Only the pixels are sent: no place, no date, no name."""
    copies, _ = render_copies(content)
    return _keep(meter.ask(READ_CARD, {}, image=copies["large"]))


def listen(meter: Meter, story: str) -> dict[str, Any]:
    """Put in order a recipe that was told."""
    return _keep(meter.ask(LISTEN, {"story": story})) | {"original": story}


def _keep(written: KeptRecipe) -> dict[str, Any]:
    if not written.ingredients and not written.steps:
        raise ModelError("no_recipe")
    values = written.model_dump(exclude={"steps", "doubts", "original"})
    values["steps"] = [
        {
            "instruction": step.instruction,
            "duration_seconds": step.minutes * 60 if step.minutes else None,
        }
        for step in written.steps
    ]
    draft = DraftContent.model_validate(values)
    return {
        "recipe": draft.model_dump(mode="json"),
        "doubts": written.doubts,
        "original": written.original,
        "notes": notes_for(written.original, draft),
    }


def rescue(meter: Meter, question: dict[str, Any], left_out: LeftOut) -> dict[str, Any]:
    """Find what can be done now. Spoiled food never reaches the model."""
    problem = question["problem"]
    recipe = DraftContent.model_validate(question["recipe"])
    notes = notes_for(problem, recipe)
    if is_spoiled(problem):
        return {"throw_away": True, "message": "", "now": [], "next_time": "", "notes": notes}
    if is_dangerous(problem):
        raise ModelError("unsafe_topic")
    data = question | {
        "recipe": recipe.model_dump(mode="json", include={"title", "ingredients", "steps"}),
        "leave_out": sorted([*left_out.groups, *left_out.foods]),
    }
    for _ in range(2):
        plan = meter.ask(RESCUE, data)
        problems = _find_problems(plan, left_out)
        if not problems:
            return plan.model_dump(mode="json") | {"notes": notes}
        data = data | {"previous": plan.model_dump(mode="json"), "problems": problems}
    raise ModelError("recipe_refused")


def _find_problems(plan: RescuePlan, left_out: LeftOut) -> list[str]:
    lines = [plan.message, plan.next_time, *plan.now]
    problems = [
        f"{found} must be left out, but this line has it: {line}"
        for line in lines
        for found in left_out.found_in(line)
    ]
    if has_link("\n".join(lines)):
        problems.append("the text must not contain a link")
    if is_dangerous("\n".join(lines)):
        problems.append("the text must not describe a dangerous technique")
    if not plan.now and not plan.throw_away:
        problems.append("say what to do now")
    return problems
