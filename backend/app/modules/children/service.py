"""Read a public recipe with the eyes of someone who cooks with a child."""

from typing import Annotated

from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.modules.catalog import reading
from app.modules.children.rules import Age, Danger, Job, Who, read_steps


class ChefStep(BaseModel):
    """One step, and who does it."""

    position: int
    instruction: str
    who: Annotated[
        dict[Age, Who],
        Field(description="By age. A child who does it still has an adult in the room."),
    ]
    dangers: Annotated[list[Danger], Field(description="Why it is not for a child alone.")]
    jobs: list[Job]


class LittleChefs(BaseModel):
    """A recipe shared between a child and an adult. Fixed rules, not a promise of safety."""

    slug: str
    title: str
    steps: list[ChefStep]


def share_recipe(db: Session, slug: str) -> LittleChefs:
    """Say for each step who does it."""
    recipe = reading.get_recipe(db, slug)
    texts = [step.instruction for step in recipe.steps]
    return LittleChefs(
        slug=slug,
        title=recipe.title,
        steps=[
            ChefStep(
                position=position,
                instruction=text,
                who=seen.who,
                dangers=list(seen.dangers),
                jobs=list(seen.jobs),
            )
            for position, (text, seen) in enumerate(
                zip(texts, read_steps(texts), strict=True), start=1
            )
        ],
    )
