"""Say what one plate of a dish costs, with the prices of a shop of the person."""

from decimal import ROUND_HALF_UP, Decimal
from uuid import UUID

from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.errors import ApiError
from app.modules.catalog.schemas import Quantity
from app.modules.planning.basket import Basket, BasketRecipe, fill_basket
from app.modules.shops.estimate import estimate_lines
from app.modules.shops.models import Shop
from app.modules.shops.schemas import ShopItem, UnpricedFood

CENT = Decimal("0.01")


class PlateFood(BaseModel):
    """What one food adds to the dish."""

    name: str
    cost: Quantity
    rough: bool = Field(description="The amounts could not be compared well.")
    old: bool = Field(description="The price is more than 60 days old.")


class PlateCost(BaseModel):
    """Only the part of each packet that goes in the dish. Foods without a price are said."""

    shop: ShopItem
    servings: int | None = Field(description="Null: the recipe does not say.")
    dish: Quantity
    plate: Quantity | None
    foods: list[PlateFood] = Field(description="The most expensive first.")
    missing: list[UnpricedFood]
    staples: list[str] = Field(description="Salt, water and the like: not counted.")


def cost_plate(
    db: Session, shop: Shop, slug: str, servings: int | None, user_id: UUID
) -> PlateCost:
    """Count one dish, whatever is at home: what is there was paid too."""
    wanted = Basket(recipes=[BasketRecipe(slug=slug, servings=servings)], use_pantry=False)
    basket = fill_basket(db, wanted, user_id)
    if not basket.dishes:
        raise ApiError(404, "not_found", "This recipe is not here.")
    lines = [line for line in basket.lines if line.at_home is None]
    estimate = estimate_lines(db, shop, lines)
    people = basket.dishes[0].servings
    foods = [
        PlateFood(name=food.name, cost=food.used, rough=food.rough, old=food.price.old)
        for food in estimate.foods
    ]
    return PlateCost(
        shop=estimate.shop,
        servings=people,
        dish=estimate.used,
        plate=(estimate.used / people).quantize(CENT, ROUND_HALF_UP) if people else None,
        foods=sorted(foods, key=lambda food: food.cost, reverse=True),
        missing=estimate.missing,
        staples=[line.name for line in basket.lines if line.at_home is not None],
    )
