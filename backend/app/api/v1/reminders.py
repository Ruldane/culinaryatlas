"""What to do tonight for the meals of tomorrow."""

from typing import Annotated

from fastapi import APIRouter, Query, Response

from app.api.v1.dependencies import CurrentUser, Db
from app.api.v1.token_access import HouseholdReader
from app.modules.reminders.calendar import write_calendar
from app.modules.reminders.schemas import CalendarOf, Reminders, Today
from app.modules.reminders.service import list_reminders

router = APIRouter(prefix="/me/reminders", tags=["planning"])


@router.get("", operation_id="listReminders")
def get_reminders(day: Annotated[Today, Query()], user: HouseholdReader, db: Db) -> Reminders:
    """Return what the meals of the next ten days ask for before their day."""
    return Reminders(items=list_reminders(db, user.id, day.today))


@router.get(
    "/calendar",
    operation_id="downloadReminders",
    response_class=Response,
    responses={200: {"content": {"text/calendar": {"schema": {"type": "string"}}}}},
)
def get_calendar(wanted: Annotated[CalendarOf, Query()], user: CurrentUser, db: Db) -> Response:
    """Return the same as a calendar file, with an alarm at seven in the evening."""
    text = write_calendar(list_reminders(db, user.id, wanted.today), wanted.language)
    return Response(
        text,
        media_type="text/calendar",
        headers={
            "Content-Disposition": 'attachment; filename="reminders.ics"',
            "Cache-Control": "no-store",
        },
    )
