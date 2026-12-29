"""Show a draft as a recipe page, whatever is still missing."""

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.catalog.models import Country
from app.modules.catalog.names import slugify
from app.modules.catalog.quantities import read_quantity
from app.modules.catalog.reading import find_author, find_parent
from app.modules.catalog.schemas import RecipeDetail
from app.modules.studio.content import DraftContent, DraftIngredient
from app.modules.studio.models import RecipeDraft


def preview_draft(db: Session, draft: RecipeDraft) -> RecipeDetail:
    """Return what the page would show. Nothing is stored."""
    return preview_content(
        db,
        DraftContent.model_validate(draft.content),
        slug=draft.recipe.slug,
        origin=draft.origin,
        source=draft.source,
        author=find_author(db, draft.recipe.owner_id),
        adapted_from=find_parent(db, draft.parent_version_id),
    )


def preview_content(db: Session, content: DraftContent, **page: Any) -> RecipeDetail:  # noqa: ANN401
    """Return words as a page, with what the page says around them."""
    chosen = select(Country.code, Country.name).where(Country.code.in_(content.countries))
    names = {row.code: row.name for row in db.execute(chosen)}
    values = content.model_dump(exclude={"countries", "terms", "ingredients", "photo"})
    times = (content.prep_minutes or 0) + (content.cook_minutes or 0)
    values |= {
        "total_minutes": content.total_minutes or times or None,
        "estimated": [],
        "countries": [
            {"code": code, "name": names[code]} for code in content.countries if code in names
        ],
        "terms": [
            {"kind": term.kind, "slug": slugify(term.name), "name": term.name}
            for term in content.terms
            if term.name
        ],
        "ingredients": [_preview_line(line) for line in content.ingredients],
        "photo": content.photo and content.photo.model_dump(),
    }
    return RecipeDetail.model_validate(values | page)


def _preview_line(line: DraftIngredient) -> dict[str, Any]:
    try:
        low, high = read_quantity(line.quantity)
    except ValueError:
        low = high = None
    words = " ".join(filter(None, [line.quantity, line.unit, line.name]))
    return {
        "section": line.section or None,
        "quantity": low,
        "quantity_max": high,
        "unit": line.unit if low else None,
        "name": line.name,
        "note": line.note or None,
        "text": f"{words}, {line.note}" if line.note else words,
    }
