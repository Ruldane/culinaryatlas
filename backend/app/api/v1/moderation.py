"""Reports, decisions and appeals."""

from uuid import UUID

from fastapi import APIRouter, Depends

from app.api.v1.dependencies import (
    Administrator,
    CurrentUser,
    Db,
    Limiter,
    require_administrator,
)
from app.modules.moderation import desk, service
from app.modules.moderation.schemas import (
    AppealAnswer,
    AppealText,
    Decision,
    ModerationDesk,
    NewReport,
    Note,
    OwnDecisions,
)

router = APIRouter(tags=["moderation"])
admin_router = APIRouter(
    prefix="/admin", tags=["admin"], dependencies=[Depends(require_administrator)]
)


@router.post("/reports", operation_id="report", status_code=204)
def report(body: NewReport, user: CurrentUser, db: Db, limiter: Limiter) -> None:
    """Ask an administrator to look at something."""
    limiter.hit("report", str(user.id), limit=20, seconds=86400)
    service.report(db, user, body)


@router.get("/me/decisions", operation_id="listOwnDecisions")
def list_own_decisions(user: CurrentUser, db: Db) -> OwnDecisions:
    """List the decisions about what the person wrote."""
    return OwnDecisions(items=desk.list_own(db, user))


@router.post("/me/decisions/{action_id}/appeal", operation_id="appeal", status_code=204)
def appeal(action_id: UUID, body: AppealText, user: CurrentUser, db: Db) -> None:
    """Answer a decision, once."""
    service.appeal(db, user, action_id, body.body)


@admin_router.get("/moderation", operation_id="openModerationDesk")
def open_desk(db: Db) -> ModerationDesk:
    """Return the reports and appeals that wait, and the latest decisions."""
    return desk.open_desk(db)


@admin_router.patch("/reports/{report_id}", operation_id="decideReport", status_code=204)
def decide(report_id: UUID, body: Decision, admin: Administrator, db: Db) -> None:
    """Decide about a report."""
    service.decide(db, admin, report_id, body)


@admin_router.post("/decisions/{action_id}/undo", operation_id="undoDecision", status_code=204)
def undo(action_id: UUID, body: Note, admin: Administrator, db: Db) -> None:
    """Show something again, or open an account again."""
    service.undo(db, admin, action_id, body.note)


@admin_router.patch("/appeals/{action_id}", operation_id="answerAppeal", status_code=204)
def answer_appeal(action_id: UUID, body: AppealAnswer, admin: Administrator, db: Db) -> None:
    """Accept or refuse an appeal."""
    service.answer_appeal(db, admin, action_id, body.accepted, body.note)
