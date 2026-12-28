"""Keep recipes. Every function takes the owner, and never touches the rows of others."""

from datetime import datetime
from typing import Any
from uuid import UUID

from sqlalchemy import ColumnElement, delete, func, literal, select, tuple_
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.core.errors import ApiError
from app.modules.catalog.cursor import decode_cursor, encode_cursor
from app.modules.catalog.models import Recipe, RecipeVersion
from app.modules.catalog.reading import is_public, summarize
from app.modules.library.models import Collection, CollectionItem, Favorite
from app.modules.library.schemas import (
    CollectionChoice,
    CollectionPage,
    CollectionSummary,
    KeptRecipes,
    KeptState,
)

PAGE = 24
MOST_COLLECTIONS = 100


def _find_recipe(db: Session, slug: str) -> UUID:
    recipe_id = db.scalar(select(Recipe.id).where(Recipe.slug == slug, is_public()))
    if recipe_id is None:
        raise ApiError(404, "not_found", "This recipe does not exist.")
    return recipe_id


def _any_recipe(slug: str) -> Any:  # noqa: ANN401
    """Also match a hidden recipe: a person can always stop keeping it."""
    return select(Recipe.id).where(Recipe.slug == slug).scalar_subquery()


def _list_kept(
    db: Session,
    table: type[Favorite | CollectionItem],
    owner: ColumnElement[bool],
    cursor: str | None,
) -> KeptRecipes:
    """Return one page. A recipe that was hidden is absent, and comes back if it is shown again."""
    query = (
        select(Recipe.id, Recipe.slug, RecipeVersion, table.created_at)
        .join(table, table.recipe_id == Recipe.id)
        .join(RecipeVersion, RecipeVersion.id == Recipe.published_version_id)
        .where(owner, is_public())
    )
    if cursor is not None:
        place, last_id = decode_cursor(cursor, datetime)
        query = query.where(tuple_(table.created_at, Recipe.id) < tuple_(literal(place), last_id))
    rows = db.execute(
        query.order_by(table.created_at.desc(), Recipe.id.desc())
        .limit(PAGE + 1)
        .options(selectinload(RecipeVersion.countries), selectinload(RecipeVersion.photo))
    ).all()
    shown = rows[:PAGE]
    more = len(rows) > len(shown)
    return KeptRecipes(
        items=[summarize(slug, version) for _, slug, version, _ in shown],
        next_cursor=encode_cursor(shown[-1].created_at, shown[-1].id) if more else None,
    )


def list_favorites(db: Session, user_id: UUID, cursor: str | None) -> KeptRecipes:
    """Return the favorites of a person, the last added first."""
    return _list_kept(db, Favorite, Favorite.user_id == user_id, cursor)


def add_favorite(db: Session, user_id: UUID, slug: str) -> None:
    """Keep a recipe. Doing it twice changes nothing."""
    values = {"user_id": user_id, "recipe_id": _find_recipe(db, slug)}
    db.execute(insert(Favorite).values(values).on_conflict_do_nothing())


def remove_favorite(db: Session, user_id: UUID, slug: str) -> None:
    """Stop keeping a recipe."""
    db.execute(
        delete(Favorite).where(Favorite.user_id == user_id, Favorite.recipe_id == _any_recipe(slug))
    )


def list_collections(db: Session, user_id: UUID) -> list[CollectionSummary]:
    """Return the collections of a person with the number of recipes that they can open."""
    count = (
        select(func.count())
        .select_from(CollectionItem)
        .join(Recipe, Recipe.id == CollectionItem.recipe_id)
        .where(CollectionItem.collection_id == Collection.id, is_public())
        .scalar_subquery()
    )
    rows = db.execute(
        select(Collection.id, Collection.name, count.label("recipe_count"))
        .where(Collection.user_id == user_id)
        .order_by(func.lower(Collection.name))
    )
    return [
        CollectionSummary(id=row.id, name=row.name, recipe_count=row.recipe_count) for row in rows
    ]


def find_collection(db: Session, user_id: UUID, collection_id: UUID) -> Collection:
    """Return a collection of this person. That of another one looks as if it did not exist."""
    collection = db.get(Collection, collection_id)
    if collection is None or collection.user_id != user_id:
        raise ApiError(404, "not_found", "This collection does not exist.")
    return collection


def create_collection(db: Session, user_id: UUID, name: str) -> CollectionSummary:
    """Start an empty collection."""
    total = db.scalar(select(func.count()).where(Collection.user_id == user_id)) or 0
    if total >= MOST_COLLECTIONS:
        raise ApiError(409, "too_many_collections", "This account has too many collections.")
    collection = Collection(user_id=user_id, name=name)
    db.add(collection)
    _flush_name(db)
    return CollectionSummary(id=collection.id, name=name, recipe_count=0)


def rename_collection(db: Session, collection: Collection, name: str) -> None:
    """Give a collection another name."""
    collection.name = name
    _flush_name(db)


def _flush_name(db: Session) -> None:
    try:
        db.flush()
    except IntegrityError as error:
        raise ApiError(409, "name_taken", "This name is already used.", fields=["name"]) from error


def open_collection(db: Session, collection: Collection, cursor: str | None) -> CollectionPage:
    """Return a collection with one page of its recipes."""
    page = _list_kept(db, CollectionItem, CollectionItem.collection_id == collection.id, cursor)
    return CollectionPage(id=collection.id, name=collection.name, **dict(page))


def add_to_collection(db: Session, collection: Collection, slug: str) -> None:
    """Put a recipe in a collection. Doing it twice changes nothing."""
    values = {"collection_id": collection.id, "recipe_id": _find_recipe(db, slug)}
    db.execute(insert(CollectionItem).values(values).on_conflict_do_nothing())


def remove_from_collection(db: Session, collection: Collection, slug: str) -> None:
    """Take a recipe out of a collection."""
    db.execute(
        delete(CollectionItem).where(
            CollectionItem.collection_id == collection.id,
            CollectionItem.recipe_id == _any_recipe(slug),
        )
    )


def describe_kept(db: Session, user_id: UUID, slug: str) -> KeptState:
    """Tell where a person keeps one recipe."""
    recipe_id = _find_recipe(db, slug)
    holds = select(CollectionItem.collection_id).where(CollectionItem.recipe_id == recipe_id)
    rows = db.execute(
        select(Collection.id, Collection.name, Collection.id.in_(holds).label("contains"))
        .where(Collection.user_id == user_id)
        .order_by(func.lower(Collection.name))
    )
    return KeptState(
        favorite=db.get(Favorite, (user_id, recipe_id)) is not None,
        collections=[
            CollectionChoice(id=row.id, name=row.name, contains=row.contains) for row in rows
        ],
    )
