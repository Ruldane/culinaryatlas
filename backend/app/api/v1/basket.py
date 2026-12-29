"""The basket: what to buy for some recipes, on the page or as a PDF."""

from datetime import date
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Query, Request, Response

from app.api.v1.dependencies import Db, Limiter, Visitor, client_address
from app.api.v1.token_access import HouseholdWriter, read_recipes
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
) -> Response:
    """Return the same list as a PDF, to print or to keep on a phone."""
    limiter.hit("basket-pdf", client_address(request), limit=20, seconds=60)
    answer = fill_basket(db, body, visitor.id if visitor else None)
    return Response(
        draw_basket(answer, language, today),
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
