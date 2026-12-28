"""Report, decide, undo and appeal. Every decision leaves a line that nobody changes."""

from uuid import UUID

from sqlalchemy import func, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.core.errors import ApiError
from app.modules.accounts.models import User
from app.modules.moderation.models import Action, Appeal, ModerationAction, Report, Target
from app.modules.moderation.schemas import Decision, NewReport
from app.modules.moderation.targets import (
    LONGEST_EXCERPT,
    Found,
    find_target,
    set_active,
    set_visible,
)
from app.modules.notifications.models import Kind
from app.modules.notifications.service import notify

# These two change something, so they can be undone and appealed.
IN_FORCE = (Action.HIDDEN, Action.SUSPENDED)


def report(db: Session, reporter: User, new: NewReport) -> None:
    """Ask an administrator to look. The same person twice about the same thing is one report."""
    found = find_target(db, reporter, new.target, new.name)
    if found.person_id == reporter.id:
        raise ApiError(409, "own_words", "You can change or delete your own words.")
    db.execute(
        insert(Report)
        .values(
            reporter_id=reporter.id,
            target=new.target,
            target_id=found.id,
            person_id=found.person_id,
            excerpt=found.excerpt[:LONGEST_EXCERPT],
            reason=new.reason,
            note=new.note,
        )
        .on_conflict_do_nothing()
    )


def record(
    db: Session, admin: User, action: Action, target: Target, found: Found, note: str
) -> ModerationAction:
    """Add a line to the record, and tell the author when something changed."""
    line = ModerationAction(
        moderator_id=admin.id,
        action=action,
        target=target,
        target_id=found.id,
        person_id=found.person_id,
        excerpt=found.excerpt,
        note=note,
    )
    db.add(line)
    db.flush()
    if action is not Action.DISMISSED and found.person_id:
        notify(db, found.person_id, Kind.MODERATION)
    return line


def decide(db: Session, admin: User, report_id: UUID, decision: Decision) -> None:
    """Decide about a report, and close every open report about the same thing."""
    row = db.scalar(select(Report).where(Report.id == report_id).with_for_update())
    if row is None or row.closed_at is not None:
        raise ApiError(404, "not_found", "This report is not waiting.")
    target, action = Target(row.target), Action(decision.action)
    found = Found(row.target_id, row.person_id, row.excerpt)
    if action is Action.HIDDEN:
        if target is Target.PERSON:
            raise ApiError(409, "nothing_to_hide", "A person cannot be hidden, only suspended.")
        set_visible(db, admin, target, row.target_id, visible=False, note=decision.note)
    if action is Action.SUSPENDED:
        if row.person_id is None:
            raise ApiError(409, "nobody_to_suspend", "Nobody on this site wrote this.")
        set_active(db, row.person_id, active=False)
        target, found = Target.PERSON, Found(row.person_id, row.person_id, row.excerpt)
    record(db, admin, action, target, found, decision.note)
    db.execute(
        update(Report)
        .where(
            Report.target == row.target,
            Report.target_id == row.target_id,
            Report.closed_at.is_(None),
        )
        .values(closed_at=func.now())
    )


def is_in_force(db: Session, line: ModerationAction) -> bool:
    """Tell whether a decision still holds: nothing was undone about the same thing since."""
    if line.action not in IN_FORCE:
        return False
    undone = select(ModerationAction.id).where(
        ModerationAction.target == line.target,
        ModerationAction.target_id == line.target_id,
        ModerationAction.action == Action.UNDONE,
        ModerationAction.created_at > line.created_at,
    )
    return not db.scalar(select(undone.exists()))


def undo(db: Session, admin: User, action_id: UUID, note: str) -> None:
    """Show again what was hidden, or open again an account."""
    line = db.scalar(
        select(ModerationAction).where(ModerationAction.id == action_id).with_for_update()
    )
    if line is None or not is_in_force(db, line):
        raise ApiError(404, "not_found", "This decision is not in force.")
    target = Target(line.target)
    if target is Target.PERSON:
        if line.person_id:
            set_active(db, line.person_id, active=True)
    else:
        set_visible(db, admin, target, line.target_id, visible=True, note=note)
    record(
        db, admin, Action.UNDONE, target, Found(line.target_id, line.person_id, line.excerpt), note
    )


def appeal(db: Session, user: User, action_id: UUID, body: str) -> None:
    """Answer a decision about the own words, once."""
    line = db.get(ModerationAction, action_id)
    if line is None or line.person_id != user.id or not is_in_force(db, line):
        raise ApiError(404, "not_found", "This decision does not exist.")
    added = db.scalar(
        insert(Appeal)
        .values(action_id=action_id, body=body)
        .on_conflict_do_nothing()
        .returning(Appeal.action_id)
    )
    if added is None:
        raise ApiError(409, "already_appealed", "You have already answered this decision.")


def answer_appeal(db: Session, admin: User, action_id: UUID, accepted: bool, note: str) -> None:
    """Undo the decision, or let it stand."""
    row = db.scalar(select(Appeal).where(Appeal.action_id == action_id).with_for_update())
    if row is None or row.closed_at is not None:
        raise ApiError(404, "not_found", "This appeal is not waiting.")
    row.closed_at = func.now()
    line = db.get_one(ModerationAction, action_id)
    if accepted:
        undo(db, admin, action_id, note)
        return
    found = Found(line.target_id, line.person_id, line.excerpt)
    record(db, admin, Action.UPHELD, Target(line.target), found, note)
