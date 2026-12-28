"""Show the result of a run. What became private since then is left out."""

from typing import Literal

from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.orchestration.models import AiRun
from app.ai.schemas.results import Note, RunResult
from app.modules.accounts.models import User
from app.modules.catalog.foods import FoodGroup
from app.modules.catalog.models import Recipe, RecipeVersion
from app.modules.catalog.reading import find_author, find_parent, is_public, summarize
from app.modules.catalog.schemas import RecipeDetail, RecipeSummary
from app.modules.studio.preview import preview_content
from app.modules.studio.service import copy_source


class SuggestedRecipe(BaseModel):
    """A recipe of the atlas. `why` is empty when no model wrote it."""

    recipe: RecipeSummary
    why: str


class RunAnswer(BaseModel):
    """The answer. `written_by` tells whether a model wrote any of its words."""

    kind: Literal["recipes", "recipe", "question", "nothing", "declined"]
    written_by: Literal["ai", "site"]
    fallback: str | None = Field(description="Why the site answered alone.")
    message: str
    enough: bool = Field(description="False: the recipes are only neighbors of the request.")
    recipes: list[SuggestedRecipe]
    recipe: RecipeDetail | None = Field(description="A recipe written by AI. It is not public.")
    changes: list[str]
    notes: list[Note]
    ingredients: list[str]
    left_out_groups: list[FoodGroup]
    left_out_foods: list[str]
    max_minutes: int | None


def read_answer(db: Session, user: User, run: AiRun) -> RunAnswer | None:
    """Return the answer of a run that succeeded."""
    if run.result is None:
        return None
    result = RunResult.model_validate(run.result)
    ids = [one.recipe_id for one in result.suggestions]
    rows = db.execute(
        select(Recipe, RecipeVersion)
        .join(RecipeVersion, RecipeVersion.id == Recipe.published_version_id)
        .where(Recipe.id.in_(ids), is_public())
    )
    visible = {recipe.id: summarize(recipe.slug, version) for recipe, version in rows}
    names = set(RunAnswer.model_fields) - {"recipes", "recipe"}
    return RunAnswer(
        **result.model_dump(include=names),
        recipes=[
            SuggestedRecipe(recipe=visible[one.recipe_id], why=one.why)
            for one in result.suggestions
            if one.recipe_id in visible
        ],
        recipe=_read_recipe(db, user, run, result),
    )


def _read_recipe(db: Session, user: User, run: AiRun, result: RunResult) -> RecipeDetail | None:
    if result.recipe is None:
        return None
    parent = db.get(RecipeVersion, run.parent_version_id) if run.parent_version_id else None
    return preview_content(
        db,
        result.recipe,
        slug="",
        origin="ai",
        source=copy_source(parent) if parent else None,
        author=find_author(db, user.id),
        adapted_from=find_parent(db, run.parent_version_id),
    )
