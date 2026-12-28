"""Choose recipes by simple rules that can be told in one line to the person."""

from collections import Counter
from dataclasses import dataclass
from math import log
from typing import Literal
from uuid import UUID

from pydantic import BaseModel
from sqlalchemy import select, union_all
from sqlalchemy.orm import Session, selectinload

from app.modules.accounts.models import Profile
from app.modules.catalog.foods import STAPLES
from app.modules.catalog.matching import CANDIDATES, LeftOut, allows
from app.modules.catalog.models import Recipe, RecipeSearch, RecipeVersion
from app.modules.catalog.reading import is_public, summarize
from app.modules.catalog.schemas import RecipeSummary
from app.modules.community.models import Follow, Reaction
from app.modules.household.preferences import read_preferences
from app.modules.library.models import Collection, CollectionItem, Favorite

SHOWN = 12
SIGNALS = 50
COUNTRY_WEIGHT = 2.0
COOK_WEIGHT = 2.0


class SuggestionReason(BaseModel):
    """Why a recipe is here. "because" is the title of a recipe that the person kept."""

    kind: Literal["country", "food", "cook", "new"]
    name: str | None = None
    because: str | None = None


class SuggestedRecipe(BaseModel):
    """A recipe with its reason."""

    recipe: RecipeSummary
    reason: SuggestionReason


class Suggestions(BaseModel):
    """Recipes to discover. Not personal: only the newest."""

    personal: bool
    items: list[SuggestedRecipe]


@dataclass(frozen=True)
class _Candidate:
    recipe: Recipe
    version: RecipeVersion
    foods: frozenset[str]


@dataclass(frozen=True)
class _Taste:
    """What the person showed, each time with the title that showed it."""

    seen: frozenset[UUID]
    countries: dict[str, str]
    foods: dict[str, str]
    cooks: dict[UUID, str]


def suggest(db: Session, user_id: UUID) -> Suggestions:
    """Return recipes that the person does not keep yet. What is left out never comes back."""
    saved = read_preferences(db, user_id)
    left_out = LeftOut(frozenset(saved.excluded_groups), frozenset(saved.excluded_foods))
    candidates = _find_candidates(db, user_id, left_out)
    if not saved.personal_suggestions:
        return Suggestions(personal=False, items=[_as_new(one) for one in candidates[:SHOWN]])
    taste = _read_taste(db, user_id)
    fresh = [one for one in candidates if one.recipe.id not in taste.seen]
    common = Counter(food for one in fresh for food in one.foods)
    scored = [_score(one, taste, common, len(fresh)) for one in fresh]
    # Stable: between two equal scores, the newest recipe comes first.
    scored.sort(key=lambda pair: -pair[0])
    return Suggestions(personal=True, items=[item for _, item in scored[:SHOWN]])


def _find_candidates(db: Session, user_id: UUID, left_out: LeftOut) -> list[_Candidate]:
    rows = db.execute(
        select(Recipe, RecipeVersion, RecipeSearch.foods)
        .join(RecipeVersion, RecipeVersion.id == Recipe.published_version_id)
        .join(RecipeSearch, RecipeSearch.recipe_id == Recipe.id)
        .where(is_public(), allows(left_out), Recipe.owner_id.is_distinct_from(user_id))
        .order_by(Recipe.published_at.desc(), Recipe.id.desc())
        .limit(CANDIDATES)
        .options(selectinload(RecipeVersion.countries), selectinload(RecipeVersion.photo))
    )
    return [
        _Candidate(recipe, version, frozenset(foods) - STAPLES) for recipe, version, foods in rows
    ]


def _read_taste(db: Session, user_id: UUID) -> _Taste:
    kept = union_all(
        select(Favorite.recipe_id).where(Favorite.user_id == user_id),
        select(Reaction.recipe_id).where(Reaction.user_id == user_id),
        select(CollectionItem.recipe_id)
        .join(Collection, Collection.id == CollectionItem.collection_id)
        .where(Collection.user_id == user_id),
    ).subquery()
    seen = frozenset(db.scalars(select(kept.c.recipe_id)))
    rows = db.execute(
        select(RecipeVersion, RecipeSearch.foods)
        .join(Recipe, Recipe.published_version_id == RecipeVersion.id)
        .join(RecipeSearch, RecipeSearch.recipe_id == Recipe.id)
        .where(Recipe.id.in_(seen), is_public())
        .order_by(Recipe.published_at.desc())
        .limit(SIGNALS)
        .options(selectinload(RecipeVersion.countries))
    ).all()
    countries: dict[str, str] = {}
    foods: dict[str, str] = {}
    for version, names in rows:
        for country in version.countries:
            countries.setdefault(country.name, version.title)
        for food in set(names) - STAPLES:
            foods.setdefault(food, version.title)
    cooks = db.execute(
        select(Profile.user_id, Profile.display_name)
        .join(Follow, Follow.followed_id == Profile.user_id)
        .where(Follow.follower_id == user_id)
    )
    return _Taste(seen, countries, foods, {row.user_id: row.display_name for row in cooks})


def _score(
    one: _Candidate, taste: _Taste, common: Counter[str], total: int
) -> tuple[float, SuggestedRecipe]:
    """Add the points. The reason shown is the one that gave the most."""
    points: list[tuple[float, SuggestionReason]] = []
    cook = taste.cooks.get(one.recipe.owner_id) if one.recipe.owner_id else None
    if cook:
        points.append((COOK_WEIGHT, SuggestionReason(kind="cook", name=cook)))
    country = next((c.name for c in one.version.countries if c.name in taste.countries), None)
    if country:
        because = taste.countries[country]
        reason = SuggestionReason(kind="country", name=country, because=because)
        points.append((COUNTRY_WEIGHT, reason))
    for food in sorted(one.foods & taste.foods.keys()):
        # Onions say little about a taste. A rare food says much.
        rarity = log((total + 1) / common[food]) / log(total + 1)
        points.append((rarity, SuggestionReason(kind="food", name=food, because=taste.foods[food])))
    if not points:
        return 0.0, _as_new(one)
    best = max(points, key=lambda pair: pair[0])[1]
    recipe = summarize(one.recipe.slug, one.version)
    return sum(value for value, _ in points), SuggestedRecipe(recipe=recipe, reason=best)


def _as_new(one: _Candidate) -> SuggestedRecipe:
    recipe = summarize(one.recipe.slug, one.version)
    return SuggestedRecipe(recipe=recipe, reason=SuggestionReason(kind="new"))
