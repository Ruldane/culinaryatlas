"""Prepare the family book of a person."""

from uuid import UUID

from sqlalchemy import delete, func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.core.errors import ApiError
from app.infrastructure.storage import FileStore
from app.modules.catalog.models import Recipe
from app.modules.journal.models import CookedMeal
from app.modules.library.models import Favorite
from app.sitewide.books.contents import Page, find_printable, read_pages
from app.sitewide.books.models import FamilyBook, FamilyBookRecipe
from app.sitewide.books.schemas import (
    MOST_RECIPES,
    BookAddition,
    BookChange,
    BookIdeas,
    BookPage,
    PrintedBook,
)


def read_book(db: Session, user_id: UUID) -> BookPage:
    """Return the book and some ideas. A person who never opened it has an empty one."""
    book = db.get(FamilyBook, user_id)
    ids = _read_ids(db, user_id)
    recipes = find_printable(db, user_id, ids)
    return BookPage(
        title=book.title if book else "",
        dedication=book.dedication if book else "",
        with_notes=book.with_notes if book else True,
        recipes=list(recipes.values()),
        gone=len(ids) - len(recipes),
        ideas=_find_ideas(db, user_id),
    )


def _read_ids(db: Session, user_id: UUID) -> list[UUID]:
    query = select(FamilyBookRecipe.recipe_id).where(FamilyBookRecipe.user_id == user_id)
    return list(db.scalars(query.order_by(FamilyBookRecipe.position)))


def _find_ideas(db: Session, user_id: UUID) -> BookIdeas:
    mine = select(Recipe.id).where(Recipe.owner_id == user_id).order_by(Recipe.id.desc())
    cooked = (
        select(CookedMeal.recipe_id)
        .where(CookedMeal.user_id == user_id, CookedMeal.recipe_id.is_not(None))
        .group_by(CookedMeal.recipe_id)
        .order_by(func.count().desc(), func.max(CookedMeal.cooked_on).desc())
    )
    favorites = (
        select(Favorite.recipe_id)
        .where(Favorite.user_id == user_id)
        .order_by(Favorite.created_at.desc())
    )
    found = {}
    for name, query in {"mine": mine, "cooked": cooked, "favorites": favorites}.items():
        ids = [one for one in db.scalars(query.limit(MOST_RECIPES)) if one]
        found[name] = list(find_printable(db, user_id, ids).values())
    return BookIdeas(**found)


def _open(db: Session, user_id: UUID) -> FamilyBook:
    """Return the book, and hold it until the change is stored."""
    db.execute(insert(FamilyBook).values(user_id=user_id).on_conflict_do_nothing())
    return db.get_one(FamilyBook, user_id, with_for_update=True, populate_existing=True)


def _find_ids(db: Session, user_id: UUID, slugs: list[str]) -> list[UUID]:
    known = {
        row.slug: row.id
        for row in db.execute(select(Recipe.slug, Recipe.id).where(Recipe.slug.in_(slugs)))
    }
    ids = [known[slug] for slug in dict.fromkeys(slugs) if slug in known]
    if len(find_printable(db, user_id, ids)) != len(set(slugs)):
        raise ApiError(
            404,
            "not_printable",
            "One of these recipes does not exist, or belongs to a cook who did not license it.",
        )
    return ids


def _fill(db: Session, user_id: UUID, ids: list[UUID]) -> None:
    db.execute(delete(FamilyBookRecipe).where(FamilyBookRecipe.user_id == user_id))
    db.add_all(
        FamilyBookRecipe(user_id=user_id, recipe_id=one, position=position)
        for position, one in enumerate(ids)
    )
    db.flush()


def change_book(db: Session, user_id: UUID, change: BookChange) -> BookPage:
    """Replace the book by what the person sees on the page."""
    ids = _find_ids(db, user_id, change.slugs)
    book = _open(db, user_id)
    book.title, book.dedication = change.title, change.dedication
    book.with_notes = change.with_notes
    _fill(db, user_id, ids)
    return read_book(db, user_id)


def add_to_book(db: Session, user_id: UUID, addition: BookAddition) -> BookPage:
    """Put recipes at the end. Nothing that is already there changes."""
    ids = _find_ids(db, user_id, addition.slugs)
    book = _open(db, user_id)
    book.title = book.title or addition.title
    book.dedication = book.dedication or addition.dedication
    chosen = list(dict.fromkeys([*_read_ids(db, user_id), *ids]))
    if len(chosen) > MOST_RECIPES:
        raise ApiError(409, "book_full", f"A book holds {MOST_RECIPES} recipes at most.")
    _fill(db, user_id, chosen)
    return read_book(db, user_id)


def open_pages(
    db: Session, store: FileStore, user_id: UUID, wanted: PrintedBook
) -> tuple[FamilyBook, list[Page]]:
    """Return what the printer needs."""
    book, ids = db.get(FamilyBook, user_id), _read_ids(db, user_id)
    pages = read_pages(db, store, user_id, ids, wanted.language, book.with_notes) if book else []
    if book is None or not pages:
        raise ApiError(409, "book_empty", "Choose one recipe at least.")
    return book, pages
