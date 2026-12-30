"""The state of the site, for administrators."""

from fastapi import APIRouter, Depends

from app.api.v1.dependencies import AppSettings, Db, require_administrator
from app.sitewide.operations.status import SiteStatus, read_status

router = APIRouter(prefix="/admin", tags=["admin"], dependencies=[Depends(require_administrator)])


@router.get("/status", operation_id="readSiteStatus")
def get_status(db: Db, settings: AppSettings) -> SiteStatus:
    """Return what waits, what failed and what the model costs."""
    return read_status(
        db, settings.ai_daily_budget, searches_by_meaning=bool(settings.embeddings_url)
    )
