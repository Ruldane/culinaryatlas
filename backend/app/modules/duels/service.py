"""Propose a duel, cook both dishes, and vote."""

from collections.abc import Iterable
from datetime import date, timedelta
from uuid import UUID

from sqlalchemy import ColumnElement, and_, exists, func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session, selectinload

from app.core.errors import ApiError
from app.modules.accounts.models import User
from app.modules.catalog.models import Recipe, RecipeVersion
from app.modules.catalog.reading import find_public, is_public, summarize
from app.modules.catalog.schemas import RecipeSummary
from app.modules.duels.models import Duel, DuelVote
from app.modules.duels.schemas import Corner, DuelView, NewDuel
from app.modules.household.pantry import today
from app.modules.journal.models import CookedMeal

SHORTEST, LONGEST = timedelta(days=3), timedelta(days=90)
MAX_OPEN = 5
MAX_SHOWN = 50


def start_duel(db: Session, user: User, new: NewDuel) -> DuelView:
    """Put two dishes face to face."""
    left, right = find_public(db, new.left)[0], find_public(db, new.right)[0]
    if left.id == right.id:
        raise ApiError(422, "invalid_request", "A duel needs two dishes.", fields=["right"])
    if not SHORTEST <= new.closes_on - today() <= LONGEST:
        raise ApiError(
            422, "invalid_request", "The vote lasts from 3 to 90 days.", fields=["closes_on"]
        )
    db.get_one(User, user.id, with_for_update={"of": User})
    waiting = db.scalar(
        select(func.count()).where(Duel.user_id == user.id, Duel.closes_on >= today())
    )
    if (waiting or 0) >= MAX_OPEN:
        raise ApiError(409, "too_many_duels", "Too many duels are open.")
    # Two people can propose the same pair at the same time: the database keeps one.
    made = db.scalar(
        insert(Duel)
        .values(user_id=user.id, left_id=left.id, right_id=right.id, closes_on=new.closes_on)
        .on_conflict_do_nothing()
        .returning(Duel.id)
    )
    if made is None:
        raise ApiError(409, "duel_exists", "These two dishes have already met.")
    return find_duel(db, user.id, made)


def list_duels(db: Session, user_id: UUID) -> list[DuelView]:
    """Return the duels whose two dishes are public."""
    closed = Duel.closes_on < today()
    rows = db.scalars(
        select(Duel)
        .where(_is_shown())
        .order_by(closed, func.abs(Duel.closes_on - today()), Duel.id)
        .limit(MAX_SHOWN)
    )
    return _describe(db, user_id, rows)


def find_duel(db: Session, user_id: UUID, duel_id: UUID) -> DuelView:
    """Return one duel."""
    found = _describe(db, user_id, db.scalars(select(Duel).where(Duel.id == duel_id, _is_shown())))
    if not found:
        raise ApiError(404, "not_found", "This duel is not here.")
    return found[0]


def vote(db: Session, user_id: UUID, duel_id: UUID, slug: str) -> DuelView:
    """Choose a dish. The choice can change until the last day."""
    duel = find_duel(db, user_id, duel_id)
    if duel.closed:
        raise ApiError(409, "duel_closed", "The vote is over.")
    if slug not in (duel.left.recipe.slug, duel.right.recipe.slug):
        raise ApiError(422, "invalid_request", "This dish is not in the duel.", fields=["slug"])
    if not duel.can_vote:
        raise ApiError(409, "cook_both_first", "Cook both dishes before voting.")
    choice = slug == duel.left.recipe.slug
    db.execute(
        insert(DuelVote)
        .values(duel_id=duel_id, user_id=user_id, for_left=choice)
        .on_conflict_do_update(
            index_elements=[DuelVote.duel_id, DuelVote.user_id],
            set_={"for_left": choice, "voted_at": func.now()},
        )
    )
    return find_duel(db, user_id, duel_id)


def withdraw_duel(db: Session, user_id: UUID, duel_id: UUID) -> None:
    """Take a duel back, while nobody else has voted."""
    duel = db.scalar(
        select(Duel).where(Duel.id == duel_id, Duel.user_id == user_id).with_for_update()
    )
    if duel is None:
        raise ApiError(404, "not_found", "This duel is not here.")
    others = exists().where(DuelVote.duel_id == duel_id, DuelVote.user_id != user_id)
    if db.scalar(select(others)):
        raise ApiError(409, "duel_has_votes", "Other people have voted.")
    db.delete(duel)


def _is_shown() -> ColumnElement[bool]:
    return and_(
        *(
            exists().where(Recipe.id == recipe_id, is_public())
            for recipe_id in (Duel.left_id, Duel.right_id)
        )
    )


def _describe(db: Session, user_id: UUID, rows: Iterable[Duel]) -> list[DuelView]:
    duels = list(rows)
    recipes = _read_recipes(db, {id_ for duel in duels for id_ in (duel.left_id, duel.right_id)})
    cooked = set(
        db.scalars(
            select(CookedMeal.recipe_id).where(
                CookedMeal.user_id == user_id, CookedMeal.recipe_id.in_(recipes)
            )
        )
    )
    votes = _read_votes(db, [duel.id for duel in duels])
    return [
        _view(duel, user_id, recipes, cooked, votes.get(duel.id, {}), today()) for duel in duels
    ]


def _view(
    duel: Duel,
    user_id: UUID,
    recipes: dict[UUID, RecipeSummary],
    cooked: set[UUID | None],
    votes: dict[UUID, bool],
    day: date,
) -> DuelView:
    left, right = recipes[duel.left_id], recipes[duel.right_id]
    closed = duel.closes_on < day
    mine = votes.get(user_id)
    # The score could lead the vote: it waits.
    shown = closed or mine is not None
    for_left = sum(votes.values())
    both = {duel.left_id, duel.right_id} <= cooked
    return DuelView(
        id=duel.id,
        left=Corner(recipe=left, cooked=duel.left_id in cooked, votes=for_left if shown else None),
        right=Corner(
            recipe=right,
            cooked=duel.right_id in cooked,
            votes=len(votes) - for_left if shown else None,
        ),
        closes_on=duel.closes_on,
        closed=closed,
        voters=len(votes),
        my_vote=None if mine is None else (left if mine else right).slug,
        can_vote=both and not closed,
        can_withdraw=duel.user_id == user_id and not votes.keys() - {user_id},
    )


def _read_recipes(db: Session, ids: set[UUID]) -> dict[UUID, RecipeSummary]:
    rows = db.execute(
        select(Recipe.id, Recipe.slug, RecipeVersion)
        .join(RecipeVersion, RecipeVersion.id == Recipe.published_version_id)
        .where(Recipe.id.in_(ids))
        .options(selectinload(RecipeVersion.countries), selectinload(RecipeVersion.photo))
    )
    return {recipe_id: summarize(slug, version) for recipe_id, slug, version in rows}


def _read_votes(db: Session, ids: list[UUID]) -> dict[UUID, dict[UUID, bool]]:
    votes: dict[UUID, dict[UUID, bool]] = {}
    for one in db.scalars(select(DuelVote).where(DuelVote.duel_id.in_(ids))):
        votes.setdefault(one.duel_id, {})[one.user_id] = one.for_left
    return votes
