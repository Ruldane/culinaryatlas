"""Find published recipes."""

from datetime import datetime
from decimal import Decimal
from typing import Annotated, Any

from pydantic import BaseModel, Field, StringConstraints
from sqlalchemy import ColumnElement, Numeric, Select, cast, func, literal, select, tuple_
from sqlalchemy.orm import Session, selectinload

from app.modules.accounts.models import Profile, User
from app.modules.catalog.content import Difficulty
from app.modules.catalog.cursor import decode_cursor, encode_cursor
from app.modules.catalog.ingredient_names import ingredient_key
from app.modules.catalog.models import (
    Ingredient,
    Recipe,
    RecipeCountry,
    RecipeIngredient,
    RecipeSearch,
    RecipeTerm,
    RecipeVersion,
    Term,
)
from app.modules.catalog.names import slugify
from app.modules.catalog.reading import is_public, summarize
from app.modules.catalog.schemas import RecipeList

# How close a misspelled word must be: "tajine" is at 0.4 of "tagine", "leek" at 0.2 of
# "lemon".
SIMILARITY = 0.4
THRESHOLD = "pg_trgm.strict_word_similarity_threshold"

ShortText = Annotated[str, StringConstraints(strip_whitespace=True, max_length=100)]


class RecipeFilters(BaseModel):
    """What a reader can ask for. Every filter given must match."""

    query: ShortText = ""
    country: Annotated[str, StringConstraints(pattern=r"^[A-Z]{2}$")] | None = None
    term: ShortText | None = None
    ingredient: Annotated[list[ShortText], Field(max_length=5)] = []
    max_time: Annotated[int, Field(gt=0, le=100_000)] | None = None
    difficulty: Difficulty | None = None
    cook: ShortText | None = None
    cursor: Annotated[str, Field(max_length=300)] | None = None
    limit: Annotated[int, Field(ge=1, le=50)] = 12


def search_recipes(
    db: Session, filters: RecipeFilters, *conditions: ColumnElement[bool]
) -> RecipeList:
    """Return one page: the best matches of the words, or else the newest recipes."""
    # A null character is valid in a request but not in PostgreSQL.
    words = filters.query.replace("\0", "")
    matches = _apply_filters(
        select(Recipe.id)
        .join(RecipeVersion, Recipe.published_version_id == RecipeVersion.id)
        .where(is_public(), *conditions),
        filters,
    )
    order: Any = Recipe.published_at
    kind: type[datetime] | type[Decimal] = datetime
    approximate = False
    if words:
        matches, order, approximate = _match_words(db, matches, words)
        kind = Decimal
    total = db.scalar(select(func.count()).select_from(matches.subquery())) or 0

    page = matches.with_only_columns(Recipe.id, Recipe.slug, RecipeVersion, order.label("place"))
    if filters.cursor is not None:
        place, last_id = decode_cursor(filters.cursor, kind)
        page = page.where(tuple_(order, Recipe.id) < tuple_(literal(place), literal(last_id)))
    rows = db.execute(
        page.order_by(order.desc(), Recipe.id.desc())
        .limit(filters.limit + 1)
        .options(selectinload(RecipeVersion.countries), selectinload(RecipeVersion.photo))
    ).all()

    shown = rows[: filters.limit]
    return RecipeList(
        items=[summarize(slug, version) for _, slug, version, _ in shown],
        total=total,
        approximate=approximate and total > 0,
        next_cursor=(
            encode_cursor(shown[-1].place, shown[-1].id) if len(rows) > len(shown) else None
        ),
    )


def _match_words(db: Session, matches: Select[Any], words: str) -> tuple[Select[Any], Any, bool]:
    """Match the words, or else the closest spellings. Say which of the two it was."""
    indexed = matches.join(RecipeSearch, RecipeSearch.recipe_id == Recipe.id)
    query = func.websearch_to_tsquery("culinary", words)
    exact = indexed.where(RecipeSearch.document.bool_op("@@")(query))
    if db.scalar(select(exact.exists())):
        return exact, _rounded(func.ts_rank(RecipeSearch.document, query)), False
    # The operator uses the index, and reads its threshold from this setting.
    db.execute(select(func.set_config(THRESHOLD, str(SIMILARITY), True)))
    asked = func.lower(func.unaccent(words))
    closeness = func.strict_word_similarity(asked, RecipeSearch.names)
    return indexed.where(asked.bool_op("<<%")(RecipeSearch.names)), _rounded(closeness), True


def _rounded(rank: Any) -> Any:  # noqa: ANN401
    """Make a rank that a cursor can hold exactly as the database compares it."""
    return func.round(cast(rank, Numeric), 6)


def _apply_filters(matches: Select[Any], filters: RecipeFilters) -> Select[Any]:
    version_id = RecipeVersion.id
    if filters.country:
        matches = matches.where(
            version_id.in_(
                select(RecipeCountry.version_id).where(
                    RecipeCountry.country_code == filters.country
                )
            )
        )
    if filters.term:
        matches = matches.where(
            version_id.in_(
                select(RecipeTerm.version_id)
                .join(Term, Term.id == RecipeTerm.term_id)
                .where(Term.slug == slugify(filters.term))
            )
        )
    for name in filters.ingredient:
        matches = matches.where(
            version_id.in_(
                select(RecipeIngredient.version_id)
                .join(Ingredient, Ingredient.id == RecipeIngredient.ingredient_id)
                .where(Ingredient.slug.in_([slugify(name), ingredient_key(name)]))
            )
        )
    if filters.cook:
        cook = select(Profile.user_id).join(User, User.id == Profile.user_id)
        cook = cook.where(Profile.handle == filters.cook.lower(), User.status == "active")
        matches = matches.where(Recipe.owner_id.in_(cook))
    if filters.max_time:
        # An unknown time is null, and null never passes this comparison.
        matches = matches.where(RecipeVersion.total_minutes <= filters.max_time)
    if filters.difficulty:
        matches = matches.where(RecipeVersion.difficulty == filters.difficulty)
    return matches
