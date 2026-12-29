"""Around the world in 80 dinners, for the signed-in person."""

from typing import Any

from fastapi import APIRouter, Response

from app.api.v1.dependencies import CurrentUser, Db, Limiter
from app.api.v1.token_access import KitchenReader, KitchenWriter
from app.modules.journeys import service
from app.modules.journeys.notebook import draw_notebook
from app.modules.journeys.schemas import (
    JourneyDinner,
    JourneyPage,
    NewJourney,
    PrintedNotebook,
)

router = APIRouter(prefix="/me/journey", tags=["journey"])

PDF_FILE = {"schema": {"type": "string", "format": "binary"}}
PDF: dict[int | str, dict[str, Any]] = {200: {"content": {"application/pdf": PDF_FILE}}}


@router.get("", operation_id="getJourney")
def get_journey(user: KitchenReader, db: Db) -> JourneyPage:
    """Return the road, the dinners so far and the next stop."""
    return service.read_page(db, user.id)


@router.post("", operation_id="startJourney", status_code=201)
def start_journey(body: NewJourney, user: KitchenWriter, db: Db) -> JourneyPage:
    """Leave today. The road holds the countries that have a recipe now."""
    return service.start_journey(db, user, body.started_on)


@router.post("/dinners", operation_id="addJourneyDinner", status_code=201)
def add_dinner(body: JourneyDinner, user: KitchenWriter, db: Db) -> JourneyPage:
    """Write a dinner of the road in the journal."""
    return service.add_dinner(db, user.id, body)


@router.delete("", operation_id="endJourney", status_code=204)
def end_journey(user: CurrentUser, db: Db) -> None:
    """Forget the road. The dinners stay in the journal."""
    db.delete(service.find_journey(db, user.id))


@router.post("/notebook", operation_id="printJourney", response_class=Response, responses=PDF)
def print_journey(body: PrintedNotebook, user: CurrentUser, db: Db, limiter: Limiter) -> Response:
    """Return the notebook as a PDF, at any point of the journey."""
    limiter.hit("journey-pdf", str(user.id), limit=20, seconds=60)
    journey = service.find_journey(db, user.id)
    state, meals = service.read_state(db, journey), service.read_meals(db, journey)
    return Response(
        draw_notebook(state, meals, body.language, body.names),
        media_type="application/pdf",
        headers={
            "Content-Disposition": 'attachment; filename="journey.pdf"',
            "Cache-Control": "no-store",
        },
    )
