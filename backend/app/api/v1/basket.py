"""The basket: what to buy for some recipes, on the page or as a PDF."""

from datetime import date
from typing import Annotated, Any
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request, Response

from app.api.v1.dependencies import Db, Limiter, Visitor, client_address
from app.api.v1.token_access import HouseholdWriter, read_recipes
from app.core.errors import ApiError
from app.infrastructure.paper import Language
from app.modules.planning.basket import (
    Basket,
    BasketAnswer,
    BasketList,
    fill_basket,
    keep_basket,
)
from app.modules.planning.basket_pdf import draw_basket
from app.modules.planning.schemas import Shopping
from app.modules.planning.shopping import describe
from app.modules.shops.estimate import estimate_lines
from app.modules.shops.paper import write_estimate
from app.modules.shops.service import find_shop

router = APIRouter(tags=["basket"])

PDF_FILE = {"schema": {"type": "string", "format": "binary"}}
PDF: dict[int | str, dict[str, Any]] = {200: {"content": {"application/pdf": PDF_FILE}}}


@router.post("/basket", operation_id="fillBasket", dependencies=[Depends(read_recipes)])
def fill(
    body: Basket, visitor: Visitor, request: Request, db: Db, limiter: Limiter
) -> BasketAnswer:
    """Add up some recipes. Nothing is stored. A pantry counts for the person who has one.

    A program never sees the pantry here: only a session does.
    """
    limiter.hit("basket", client_address(request), limit=120, seconds=60)
    return fill_basket(db, body, visitor.id if visitor else None)


@router.post("/basket/pdf", operation_id="printBasket", response_class=Response, responses=PDF)
def print_basket(
    body: Basket,
    visitor: Visitor,
    request: Request,
    db: Db,
    limiter: Limiter,
    today: date,
    language: Annotated[Language, Query()] = "en",
    shop: Annotated[UUID | None, Query(description="A shop of the person: adds its price.")] = None,
) -> Response:
    """Return the same list as a PDF, to print or to keep on a phone."""
    limiter.hit("basket-pdf", client_address(request), limit=20, seconds=60)
    answer = fill_basket(db, body, visitor.id if visitor else None)
    estimate = None
    if shop:
        if visitor is None:
            raise ApiError(401, "unauthorized", "Sign in first.")
        lines = [line for line in answer.lines if line.at_home is None]
        estimate = estimate_lines(db, find_shop(db, visitor.id, shop), lines)
    return Response(
        draw_basket(answer, language, today, write_estimate(estimate, language)),
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="shopping-list-{today}.pdf"',
            "Cache-Control": "no-store",
        },
    )


@router.post("/me/shopping-lists/from-basket", operation_id="keepBasket", status_code=201)
def keep(body: BasketList, user: HouseholdWriter, db: Db) -> Shopping:
    """Keep the basket as a shopping list, to tick in the shop."""
    return describe(db, keep_basket(db, user.id, body))
