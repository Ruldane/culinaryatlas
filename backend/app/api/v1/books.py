"""The family book, for its owner only."""

from typing import Any

from fastapi import APIRouter, Response

from app.api.v1.dependencies import CurrentUser, Db, Limiter, Store
from app.api.v1.token_access import HouseholdReader, HouseholdWriter
from app.sitewide.books import service
from app.sitewide.books.printing import draw_book
from app.sitewide.books.schemas import BookAddition, BookChange, BookPage, PrintedBook

router = APIRouter(prefix="/me/book", tags=["book"])

PDF_FILE = {"schema": {"type": "string", "format": "binary"}}
PDF: dict[int | str, dict[str, Any]] = {200: {"content": {"application/pdf": PDF_FILE}}}


@router.get("", operation_id="getFamilyBook")
def get_family_book(user: HouseholdReader, db: Db) -> BookPage:
    """Return the book, and the recipes that could go in it."""
    return service.read_book(db, user.id)


@router.put("", operation_id="changeFamilyBook")
def change_family_book(body: BookChange, user: CurrentUser, db: Db) -> BookPage:
    """Replace the words and the recipes. Empty ones empty the book."""
    return service.change_book(db, user.id, body)


@router.post("/recipes", operation_id="addToFamilyBook")
def add_to_family_book(body: BookAddition, user: HouseholdWriter, db: Db) -> BookPage:
    """Add recipes at the end. Nothing is removed nor replaced."""
    return service.add_to_book(db, user.id, body)


@router.post("/pdf", operation_id="printFamilyBook", response_class=Response, responses=PDF)
def print_family_book(
    body: PrintedBook, user: CurrentUser, db: Db, store: Store, limiter: Limiter
) -> Response:
    """Return the book as a PDF. It holds private notes when the person kept them."""
    limiter.hit("book-pdf", str(user.id), limit=6, seconds=60)
    book, pages = service.open_pages(db, store, user.id, body)
    return Response(
        draw_book(book.title, book.dedication, pages, body.language),
        media_type="application/pdf",
        headers={
            "Content-Disposition": 'attachment; filename="family-book.pdf"',
            "Cache-Control": "no-store",
        },
    )
