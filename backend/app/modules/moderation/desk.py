"""What administrators and authors read about the decisions."""

from collections.abc import Sequence
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.accounts.models import Profile, User
from app.modules.catalog.schemas import AuthorName
from app.modules.moderation.models import Action, Appeal, ModerationAction, Reason, Report, Target
from app.modules.moderation.schemas import (
    ActionItem,
    AppealItem,
    ModerationDesk,
    OwnDecision,
    ReportItem,
)
from app.modules.moderation.service import is_in_force
from app.modules.moderation.targets import find_address, names_of

MOST = 100


def open_desk(db: Session) -> ModerationDesk:
    """Return what waits, and the latest decisions."""
    reports = db.scalars(
        select(Report).where(Report.closed_at.is_(None)).order_by(Report.created_at).limit(MOST)
    ).all()
    appeals = db.execute(
        select(Appeal, ModerationAction)
        .join(ModerationAction, ModerationAction.id == Appeal.action_id)
        .where(Appeal.closed_at.is_(None))
        .order_by(Appeal.created_at)
        .limit(MOST)
    ).all()
    actions = db.scalars(
        select(ModerationAction).order_by(ModerationAction.created_at.desc()).limit(MOST)
    ).all()
    lines: Sequence[ModerationAction] = [*actions, *(line for _, line in appeals)]
    names = names_of(
        db,
        {row.person_id for row in reports}
        | {row.reporter_id for row in reports}
        | {line.person_id for line in lines}
        | {line.moderator_id for line in lines},
    )
    return ModerationDesk(
        reports=[_describe_report(db, row, names) for row in reports],
        appeals=[
            AppealItem(
                decision=_describe_action(db, line, names),
                body=row.body,
                created_at=row.created_at,
            )
            for row, line in appeals
        ],
        actions=[_describe_action(db, line, names) for line in actions],
    )


def _name(names: dict[UUID, Profile], person_id: UUID | None) -> AuthorName | None:
    profile = names.get(person_id) if person_id else None
    return AuthorName.model_validate(profile) if profile else None


def _describe_report(db: Session, row: Report, names: dict[UUID, Profile]) -> ReportItem:
    target = Target(row.target)
    return ReportItem(
        id=row.id,
        target=target,
        excerpt=row.excerpt,
        recipe_slug=find_address(db, target, row.target_id),
        person=_name(names, row.person_id),
        reporter=_name(names, row.reporter_id),
        reason=Reason(row.reason),
        note=row.note,
        created_at=row.created_at,
    )


def _describe_action(db: Session, line: ModerationAction, names: dict[UUID, Profile]) -> ActionItem:
    return ActionItem(
        id=line.id,
        action=Action(line.action),
        target=Target(line.target),
        excerpt=line.excerpt,
        note=line.note,
        person=_name(names, line.person_id),
        moderator=_name(names, line.moderator_id),
        created_at=line.created_at,
        in_force=is_in_force(db, line),
    )


def list_own(db: Session, user: User) -> list[OwnDecision]:
    """Return the decisions about what a person wrote. A dismissed report stays unknown to them."""
    rows = db.execute(
        select(ModerationAction, Appeal)
        .outerjoin(Appeal, Appeal.action_id == ModerationAction.id)
        .where(ModerationAction.person_id == user.id, ModerationAction.action != Action.DISMISSED)
        .order_by(ModerationAction.created_at.desc())
        .limit(MOST)
    )
    return [
        OwnDecision(
            id=line.id,
            action=Action(line.action),
            target=Target(line.target),
            excerpt=line.excerpt,
            note=line.note,
            created_at=line.created_at,
            appeal=answer.body if answer else None,
            may_appeal=answer is None and is_in_force(db, line),
        )
        for line, answer in rows
    ]
