"""Ask the home what to eat, count, and name the winner."""

from collections import Counter
from datetime import UTC, datetime, timedelta
from uuid import UUID

from sqlalchemy import ColumnElement, delete, func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session, selectinload

from app.core.errors import ApiError
from app.modules.accounts.models import Profile
from app.modules.catalog.matching import LeftOut
from app.modules.catalog.models import Recipe, RecipeVersion
from app.modules.catalog.reading import find_public, is_public, summarize
from app.modules.homes.models import Home, HomeMember
from app.modules.homes.service import find_home
from app.modules.household.pantry import today
from app.modules.ideas.waste import personal_limits
from app.modules.notifications.models import Kind
from app.modules.notifications.service import notify
from app.modules.votes.choosing import choose_dishes
from app.modules.votes.models import Ballot, HomeVote, VoteDish
from app.modules.votes.schemas import Vote, VotedDish, VoteQuestion

SHOWN = 10
FURTHEST = timedelta(days=35)


def home_of(db: Session, user_id: UUID, *, lock: bool = False) -> Home:
    """Return the home that votes."""
    home = find_home(db, user_id, lock=lock)
    if home is None:
        raise ApiError(409, "no_home", "A vote needs a home.")
    return home


def start_vote(db: Session, user_id: UUID, wanted: VoteQuestion) -> HomeVote:
    """Ask the question to everyone at home."""
    home = home_of(db, user_id, lock=True)
    # A person can be a day ahead of the clock of the server, or a day behind.
    if not timedelta(days=-1) <= wanted.day - today() <= FURTHEST:
        raise ApiError(422, "invalid_request", "Choose a day of the next weeks.", fields=["day"])
    running = select(HomeVote.id).where(HomeVote.home_id == home.id, _is_open())
    if db.scalar(running) is not None:
        raise ApiError(409, "vote_open", "Another vote is open.")
    recipes = [find_public(db, slug)[0].id for slug in wanted.slugs]
    recipes = recipes or choose_dishes(db, user_id)
    if len(recipes) < 2:
        raise ApiError(409, "no_dishes", "There are not enough dishes to choose from.")
    now = datetime.now(UTC)
    vote = HomeVote(
        home_id=home.id,
        user_id=user_id,
        day=wanted.day,
        closes_at=now + timedelta(minutes=wanted.minutes),
    )
    db.add(vote)
    db.flush()
    db.add_all(
        VoteDish(vote_id=vote.id, recipe_id=recipe, position=position)
        for position, recipe in enumerate(recipes)
    )
    db.flush()
    for member in _members(db, home.id):
        notify(db, member, Kind.VOTE, actor_id=user_id)
    return vote


def list_votes(db: Session, user_id: UUID) -> list[Vote]:
    """Return the latest votes of the home."""
    home = home_of(db, user_id)
    rows = db.scalars(
        select(HomeVote)
        .where(HomeVote.home_id == home.id)
        .order_by(HomeVote.id.desc())
        .limit(SHOWN)
    ).all()
    return [describe(db, vote, user_id) for vote in rows]


def find_vote(db: Session, user_id: UUID, vote_id: UUID) -> HomeVote:
    """Return a vote of the home. Locked: two people can vote last."""
    vote = db.get(HomeVote, vote_id, with_for_update=True)
    if vote is None or vote.home_id != home_of(db, user_id).id:
        raise ApiError(404, "not_found", "This vote does not exist.")
    return vote


def cast(db: Session, user_id: UUID, vote: HomeVote, slug: str) -> None:
    """Choose a dish, or change one's mind. The last ballot closes the vote."""
    if vote.closes_at <= datetime.now(UTC):
        raise ApiError(409, "vote_closed", "This vote is over.")
    recipe_id = db.scalar(
        select(VoteDish.recipe_id)
        .join(Recipe, Recipe.id == VoteDish.recipe_id)
        .where(VoteDish.vote_id == vote.id, Recipe.slug == slug)
    )
    if recipe_id is None:
        raise ApiError(404, "not_found", "This dish is not in the vote.")
    statement = insert(Ballot).values(vote_id=vote.id, user_id=user_id, recipe_id=recipe_id)
    db.execute(
        statement.on_conflict_do_update(
            index_elements=["vote_id", "user_id"], set_={"recipe_id": recipe_id}
        )
    )
    members = _members(db, vote.home_id)
    voted = select(func.count()).where(Ballot.vote_id == vote.id, Ballot.user_id.in_(members))
    if db.scalar(voted) == len(members):
        vote.closes_at = datetime.now(UTC)
        db.flush()
        _tell(db, vote)


def stop_vote(db: Session, user_id: UUID, vote: HomeVote) -> None:
    """Take the question back."""
    if vote.user_id != user_id:
        raise ApiError(403, "not_yours", "Only the one who asked can stop this vote.")
    db.execute(delete(HomeVote).where(HomeVote.id == vote.id))


def announce(db: Session) -> None:
    """Name the winner of the votes whose hour has passed. Each one once."""
    over = select(HomeVote).where(~_is_open(), HomeVote.announced_at.is_(None))
    for vote in db.scalars(over.with_for_update(skip_locked=True)).all():
        _tell(db, vote)


def _tell(db: Session, vote: HomeVote) -> None:
    vote.announced_at = datetime.now(UTC)
    winner = _find_winner(_read_dishes(db, vote), _count(db, vote))
    if winner is None:
        return
    for member in _members(db, vote.home_id):
        notify(db, member, Kind.WINNER, recipe_id=winner[0].id)


def describe(db: Session, vote: HomeVote, user_id: UUID) -> Vote:
    """Return a vote as this person sees it. The counts wait for the end."""
    is_open = vote.closes_at > datetime.now(UTC)
    dishes, count = _read_dishes(db, vote), _count(db, vote)
    winner = None if is_open else _find_winner(dishes, count)
    mine = db.scalar(
        select(Recipe.slug)
        .join(Ballot, Ballot.recipe_id == Recipe.id)
        .where(Ballot.vote_id == vote.id, Ballot.user_id == user_id)
    )
    name = select(Profile.display_name).where(Profile.user_id == vote.user_id)
    limits = personal_limits(db, user_id)
    return Vote(
        id=vote.id,
        day=vote.day,
        started_by=db.scalar(name) or "",
        yours=vote.user_id == user_id,
        closes_at=vote.closes_at,
        open=is_open,
        dishes=[
            VotedDish(
                recipe=summarize(recipe.slug, version),
                votes=None if is_open else count[recipe.id],
                left_out=_find_left_out(limits, version),
            )
            for recipe, version in dishes
        ],
        voted=count.total(),
        members=len(_members(db, vote.home_id)),
        mine=mine,
        winner=winner[0].slug if winner else None,
    )


Dishes = list[tuple[Recipe, RecipeVersion]]


def _read_dishes(db: Session, vote: HomeVote) -> Dishes:
    rows = db.execute(
        select(Recipe, RecipeVersion)
        .join(VoteDish, VoteDish.recipe_id == Recipe.id)
        .join(RecipeVersion, RecipeVersion.id == Recipe.published_version_id)
        .where(VoteDish.vote_id == vote.id, is_public())
        .order_by(VoteDish.position)
        .options(selectinload(RecipeVersion.ingredients))
    )
    return [(recipe, version) for recipe, version in rows]


def _count(db: Session, vote: HomeVote) -> Counter[UUID]:
    return Counter(db.scalars(select(Ballot.recipe_id).where(Ballot.vote_id == vote.id)).all())


def _find_winner(dishes: Dishes, count: Counter[UUID]) -> tuple[Recipe, RecipeVersion] | None:
    # max keeps the first of equal ones.
    best = max(dishes, key=lambda dish: count[dish[0].id], default=None)
    return best if best and count[best[0].id] else None


def _find_left_out(limits: LeftOut, version: RecipeVersion) -> list[str]:
    found = [word for line in version.ingredients for word in limits.found_in(line.text)]
    return list(dict.fromkeys(found))


def _members(db: Session, home_id: UUID) -> list[UUID]:
    return list(db.scalars(select(HomeMember.user_id).where(HomeMember.home_id == home_id)))


def _is_open() -> ColumnElement[bool]:
    return HomeVote.closes_at > func.now()
