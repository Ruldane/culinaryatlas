"""How long the site keeps what nobody deletes. The privacy page repeats these numbers."""

from datetime import timedelta

from sqlalchemy import delete, func
from sqlalchemy.orm import Session

from app.ai.orchestration.models import AiCall, AssistantThread
from app.modules.accounts.models import Invitation
from app.modules.dinners.models import Dinner
from app.modules.homes.service import close_empty
from app.modules.moderation.models import ModerationAction, Report
from app.modules.notifications.models import Notification
from app.modules.outbox.models import OutboxEvent
from app.modules.postcards.models import Postcard
from app.modules.postcards.service import LIFETIME as POSTCARDS
from app.modules.privacy.models import ErasedAccount
from app.modules.suppers.models import Supper

ASSISTANT = timedelta(days=180)
NEWS = timedelta(days=90)
CLOSED_REPORTS = timedelta(days=365)
# It can hold the name of a guest who has no account.
PAST_DINNERS = timedelta(days=30)
# Longer than the reports: they show whether the same person was already warned.
DECISIONS = timedelta(days=2 * 365)
# Costs and delays only, without words.
MODEL_CALLS = timedelta(days=400)
FAILED_WORK = timedelta(days=30)
UNUSED_INVITATIONS = timedelta(days=30)
# Longer than any backup, so that a restored one can be cleaned.
ERASED_ACCOUNTS = timedelta(days=60)


def forget_old(db: Session) -> None:
    """Delete what is older than its delay."""
    now = func.now()
    for statement in (
        delete(AssistantThread).where(AssistantThread.updated_at < now - ASSISTANT),
        delete(Notification).where(Notification.created_at < now - NEWS),
        delete(Report).where(Report.closed_at < now - CLOSED_REPORTS),
        delete(ModerationAction).where(ModerationAction.created_at < now - DECISIONS),
        delete(Dinner).where(Dinner.serve_at < now - PAST_DINNERS),
        delete(Supper).where(Supper.opens_at < now - PAST_DINNERS),
        delete(Postcard).where(Postcard.created_at < now - POSTCARDS),
        delete(AiCall).where(AiCall.created_at < now - MODEL_CALLS),
        # Its payload can hold an address.
        delete(OutboxEvent).where(OutboxEvent.failed_at < now - FAILED_WORK),
        delete(ErasedAccount).where(ErasedAccount.erased_at < now - ERASED_ACCOUNTS),
        delete(Invitation).where(
            Invitation.used_at.is_(None), Invitation.expires_at < now - UNUSED_INVITATIONS
        ),
    ):
        db.execute(statement)
    close_empty(db)
