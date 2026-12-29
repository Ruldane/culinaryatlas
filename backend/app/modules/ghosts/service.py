"""Meet a recipe without its name, ask for clues, and guess."""

from uuid import UUID

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.core.errors import ApiError
from app.modules.accounts.models import User
from app.modules.catalog.matching import LeftOut, allows
from app.modules.catalog.models import (
    Recipe,
    RecipeIngredient,
    RecipeSearch,
    RecipeVersion,
)
from app.modules.catalog.reading import is_public, summarize
from app.modules.ghosts.clues import judge, write_clues
from app.modules.ghosts.models import Ghost
from app.modules.ghosts.schemas import Clue, GhostPage, GhostView, GuessAnswer
from app.modules.household.preferences import read_preferences

FEWEST_FOODS = 3


def read_page(db: Session, user_id: UUID) -> GhostPage:
    """Return the open ghost of a person, and their score."""
    row = _find(db, user_id)
    rows = db.execute(
        select(Ghost.status, func.count()).where(Ghost.user_id == user_id).group_by(Ghost.status)
    )
    score = {row[0]: row[1] for row in rows}
    return GhostPage(
        ghost=_describe(db, *row) if row else None,
        found=score.get("found", 0),
        escaped=score.get("escaped", 0),
    )


def meet_ghost(db: Session, user: User) -> GhostView:
    """Choose a recipe that the person has not met. What they leave out stays out."""
    db.get_one(User, user.id, with_for_update={"of": User})
    if _find(db, user.id):
        raise ApiError(409, "ghost_waiting", "A ghost is already here.")
    # Its recipe has left the site.
    db.execute(delete(Ghost).where(Ghost.user_id == user.id, Ghost.status == "open"))
    saved = read_preferences(db, user.id)
    left_out = LeftOut(frozenset(saved.excluded_groups), frozenset(saved.excluded_foods))
    met = select(Ghost.recipe_id).where(Ghost.user_id == user.id)
    foods = (
        select(func.count())
        .where(RecipeIngredient.version_id == RecipeVersion.id)
        .correlate(RecipeVersion)
        .scalar_subquery()
    )
    row = db.execute(
        select(Recipe, RecipeVersion)
        .join(RecipeVersion, RecipeVersion.id == Recipe.published_version_id)
        .join(RecipeSearch, RecipeSearch.recipe_id == Recipe.id)
        .where(is_public(), allows(left_out), Recipe.id.not_in(met), foods >= FEWEST_FOODS)
        .order_by(func.random())
        .limit(1)
    ).one_or_none()
    if row is None:
        raise ApiError(409, "no_ghost", "There is no new recipe to guess.")
    recipe, version = row
    clues = _write(db, version)
    ghost = Ghost(user_id=user.id, recipe_id=recipe.id, clues=[clue.model_dump() for clue in clues])
    db.add(ghost)
    db.flush()
    db.refresh(ghost)
    return _describe(db, ghost, recipe, version)


def ask_clue(db: Session, user_id: UUID) -> GhostView:
    """Show one more clue."""
    ghost, recipe, version = _get(db, user_id)
    if ghost.revealed >= len(ghost.clues):
        raise ApiError(409, "no_more_clues", "The ghost has said everything.")
    ghost.revealed += 1
    return _describe(db, ghost, recipe, version)


def guess(db: Session, user_id: UUID, title: str) -> GuessAnswer:
    """Compare a name with that of the recipe."""
    ghost, recipe, version = _get(db, user_id)
    ghost.guesses += 1
    answer = judge(title, version.title)
    if answer == "found":
        ghost.status = "found"
    return GuessAnswer(answer=answer, ghost=_describe(db, ghost, recipe, version))


def give_up(db: Session, user_id: UUID) -> GhostView:
    """Let the ghost go. It says its name."""
    ghost, recipe, version = _get(db, user_id)
    ghost.status = "escaped"
    return _describe(db, ghost, recipe, version)


def _find(
    db: Session, user_id: UUID, lock: bool = False
) -> tuple[Ghost, Recipe, RecipeVersion] | None:
    query = (
        select(Ghost, Recipe, RecipeVersion)
        .join(Recipe, Recipe.id == Ghost.recipe_id)
        .join(RecipeVersion, RecipeVersion.id == Recipe.published_version_id)
        .where(Ghost.user_id == user_id, Ghost.status == "open", is_public())
    )
    if lock:
        query = query.with_for_update(of=Ghost)
    row = db.execute(query).one_or_none()
    return (row[0], row[1], row[2]) if row else None


def _get(db: Session, user_id: UUID) -> tuple[Ghost, Recipe, RecipeVersion]:
    row = _find(db, user_id, lock=True)
    if row is None:
        raise ApiError(404, "not_found", "There is no ghost here.")
    return row


def _write(db: Session, version: RecipeVersion) -> list[Clue]:
    """Return the clues: what every kitchen has first, what only this dish has last."""
    ids = {line.ingredient_id for line in version.ingredients if line.ingredient_id}
    rows = db.execute(
        select(RecipeIngredient.ingredient_id, func.count())
        .where(RecipeIngredient.ingredient_id.in_(ids))
        .group_by(RecipeIngredient.ingredient_id)
    )
    common = {row[0]: row[1] for row in rows}
    lines = sorted(version.ingredients, key=lambda line: -common.get(line.ingredient_id, 0))
    return write_clues(
        version.title,
        [line.name for line in lines],
        [country.name for country in version.countries],
        [step.instruction for step in version.steps],
    )


def _describe(db: Session, ghost: Ghost, recipe: Recipe, version: RecipeVersion) -> GhostView:
    groups = db.scalar(select(RecipeSearch.groups).where(RecipeSearch.recipe_id == recipe.id))
    shown = [Clue.model_validate(clue) for clue in ghost.clues[: ghost.revealed]]
    return GhostView.model_validate(
        {
            "id": ghost.id,
            "status": ghost.status,
            "contains": sorted(groups or []),
            "clues": shown,
            "clues_left": len(ghost.clues) - ghost.revealed,
            "guesses": ghost.guesses,
            "recipe": None if ghost.status == "open" else summarize(recipe.slug, version),
        }
    )
