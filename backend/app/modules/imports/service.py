"""Ask for pages, and follow what became of them."""

from urllib.parse import unquote, urlsplit
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.core.errors import ApiError
from app.modules.catalog.models import Country
from app.modules.imports.models import ImportItem, ImportStatus
from app.modules.imports.schemas import ImportedPage
from app.modules.outbox.service import enqueue
from app.modules.studio.models import DraftStatus, RecipeDraft

RUN = "imports.run"
SHOWN = 200
_HOST = "en.wikibooks.org"
_BOOK = "Cookbook:"


def _read_title(page: str) -> str:
    """Accept a title or an address of the approved book, and nothing else."""
    title = page
    if "://" in page:
        parts = urlsplit(page)
        if parts.netloc != _HOST or not parts.path.startswith("/wiki/"):
            title = ""
        else:
            title = unquote(parts.path.removeprefix("/wiki/"))
    title = " ".join(title.replace("_", " ").split())
    name = title.removeprefix(_BOOK).strip()
    if not title.startswith(_BOOK) or not name or set(title) & set("#<>[]|{}\x00"):
        raise ApiError(
            422, "source_not_allowed", "Only pages of the approved cookbook.", fields=["pages"]
        )
    # The site itself starts every title with a capital letter.
    return f"{_BOOK}{name[0].upper()}{name[1:]}"


def request_imports(db: Session, pages: list[str], country: str, admin_id: UUID | None) -> None:
    """Put pages in the queue. A refused one is tried again, any other one is left as it is."""
    if db.get(Country, country) is None:
        raise ApiError(422, "unknown_country", "This country is not listed.", fields=["country"])
    for title in dict.fromkeys(_read_title(page) for page in pages):
        values = {"page": title, "country_code": country, "requested_by": admin_id}
        again = values | {"status": ImportStatus.WAITING, "reason": None, "updated_at": func.now()}
        db.execute(
            insert(ImportItem)
            .values(values)
            .on_conflict_do_update(
                index_elements=[ImportItem.page],
                set_=again,
                where=ImportItem.status == ImportStatus.REFUSED,
            )
        )
    enqueue(db, RUN, {})


def list_imports(db: Session) -> list[ImportedPage]:
    """Return the latest pages first."""
    query = (
        select(ImportItem, RecipeDraft.status)
        .outerjoin(RecipeDraft, RecipeDraft.recipe_id == ImportItem.recipe_id)
        .order_by(ImportItem.updated_at.desc(), ImportItem.id.desc())
        .limit(SHOWN)
    )
    return [_describe(item, draft_status) for item, draft_status in db.execute(query)]


def _describe(item: ImportItem, draft_status: str | None) -> ImportedPage:
    removed = item.status == ImportStatus.STAGED and item.recipe_id is None
    return ImportedPage.model_validate(
        {
            "id": item.id,
            "page": item.page,
            "country_code": item.country_code,
            "status": "removed" if removed else item.status,
            "reason": item.reason,
            "recipe_id": item.recipe_id,
            "in_review": draft_status == DraftStatus.SUBMITTED,
            "updated_at": item.updated_at,
        }
    )
