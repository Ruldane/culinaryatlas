"""Import of recipes from the approved source, by administrators."""

from fastapi import APIRouter

from app.api.v1.dependencies import Administrator, Db
from app.modules.imports import service
from app.modules.imports.schemas import ImportList, ImportRequest

router = APIRouter(prefix="/admin/imports", tags=["admin"])


@router.get("", operation_id="listImports")
def list_imports(_admin: Administrator, db: Db) -> ImportList:
    """List the imported pages, the latest first."""
    return ImportList(items=service.list_imports(db))


@router.post("", operation_id="requestImports", status_code=202)
def request_imports(body: ImportRequest, admin: Administrator, db: Db) -> ImportList:
    """Ask for pages. Their recipes then wait for approval."""
    service.request_imports(db, body.pages, body.country, admin.id)
    return ImportList(items=service.list_imports(db))
