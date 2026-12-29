"""Several dishes that are ready together, for one pair of hands."""

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.errors import ApiError
from app.modules.catalog.models import Recipe, RecipeVersion
from app.modules.catalog.reading import is_public, summarize
from app.modules.catalog.schemas import RecipeSummary

# A step without a time takes about this long, when the recipe says nothing else.
USUAL = 4 * 60
SHORTEST, LONGEST = 60, 20 * 60


class Dishes(BaseModel):
    """What to cook together."""

    model_config = ConfigDict(extra="forbid")

    slug: Annotated[list[Annotated[str, Field(max_length=200)]], Field(min_length=1, max_length=5)]


class TimedStep(BaseModel):
    """One step, placed backward from the moment when everything is served."""

    dish: int
    step: int
    instruction: str
    starts_before: int = Field(description="Seconds between its start and the meal.")
    seconds: int
    hands: bool = Field(description="False: it cooks or rests by itself.")
    estimated: bool = Field(description="The recipe gives no time for this step.")


class Timeline(BaseModel):
    """Every step of every dish, in the order to do them."""

    recipes: list[RecipeSummary]
    seconds: int
    steps: list[TimedStep]


@dataclass(frozen=True)
class Work:
    """One step before it has a place."""

    instruction: str
    seconds: int
    hands: bool
    estimated: bool


def measure(version: RecipeVersion) -> list[Work]:
    """Give a time to every step. Those of the recipe never change."""
    timed = sum(step.duration_seconds or 0 for step in version.steps)
    open_steps = [step for step in version.steps if not step.duration_seconds]
    said = ((version.prep_minutes or 0) + (version.cook_minutes or 0)) * 60
    share = (said - timed) // len(open_steps) if open_steps and said > timed else USUAL
    share = min(max(share, SHORTEST), LONGEST)
    return [
        Work(
            step.instruction,
            step.duration_seconds or share,
            hands=not step.duration_seconds,
            estimated=not step.duration_seconds,
        )
        for step in version.steps
    ]


def place(dishes: Sequence[Sequence[Work]]) -> list[TimedStep]:
    """Go back from the meal, step after step. The hands do one thing at a time."""
    waiting = [list(enumerate(dish, 1)) for dish in dishes]
    # Seconds before the meal: when each dish, and the hands, must be done with what is placed.
    ready = [0] * len(dishes)
    hands = 0
    placed: list[TimedStep] = []
    while any(waiting):
        ends = [
            (max(ready[number], hands) if steps[-1][1].hands else ready[number], number)
            for number, steps in enumerate(waiting)
            if steps
        ]
        # The closest to the meal. When two are equal, the longest dish has the least time to lose.
        end, dish = min(
            ends, key=lambda one: (one[0], -sum(work.seconds for _, work in waiting[one[1]]))
        )
        step, work = waiting[dish].pop()
        start = end + work.seconds
        ready[dish] = start
        if work.hands:
            hands = start
        placed.append(
            TimedStep(
                dish=dish,
                step=step,
                instruction=work.instruction,
                starts_before=start,
                seconds=work.seconds,
                hands=work.hands,
                estimated=work.estimated,
            )
        )
    return sorted(placed, key=lambda one: (-one.starts_before, one.hands, one.dish, one.step))


def make_timeline(db: Session, slugs: list[str]) -> Timeline:
    """Plan public recipes together, in the order they were given."""
    rows = db.execute(
        select(Recipe.slug, RecipeVersion)
        .join(RecipeVersion, RecipeVersion.id == Recipe.published_version_id)
        .where(Recipe.slug.in_(slugs), is_public())
        .options(selectinload(RecipeVersion.steps))
    )
    versions = {row[0]: row[1] for row in rows}
    wanted = list(dict.fromkeys(slugs))
    if set(wanted) - set(versions):
        raise ApiError(404, "not_found", "One of these recipes does not exist.")
    steps = place([measure(versions[slug]) for slug in wanted])
    return Timeline(
        recipes=[summarize(slug, versions[slug]) for slug in wanted],
        seconds=max((step.starts_before for step in steps), default=0),
        steps=steps,
    )
