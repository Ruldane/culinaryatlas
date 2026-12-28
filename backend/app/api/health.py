"""Probes for Docker, the web server and the status line of the frontend."""

from typing import Literal

from fastapi import APIRouter, Request, Response
from pydantic import BaseModel

from app.core.readiness import ReadinessReport, check_readiness

router = APIRouter(tags=["health"])


class Health(BaseModel):
    """The process is alive."""

    status: Literal["ok"] = "ok"


@router.get("/health", operation_id="getHealth")
def get_health() -> Health:
    """Answer as long as the process runs, whatever the state of other services."""
    return Health()


@router.get(
    "/ready",
    operation_id="getReadiness",
    responses={503: {"model": ReadinessReport, "description": "A dependency is unavailable"}},
)
def get_readiness(request: Request, response: Response) -> ReadinessReport:
    """Answer 200 when the database and the job queue can be used, else 503."""
    report = check_readiness(request.app.state.dependency_checks)
    if not report.ready:
        response.status_code = 503
    return report
