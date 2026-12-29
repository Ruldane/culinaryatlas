"""A basket of recipes, turned into what to buy. It lives in the browser: nothing is stored."""

from decimal import Decimal
from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.errors import ApiError
from app.modules.catalog.models import Recipe, RecipeVersion
from app.modules.catalog.reading import is_public
from app.modules.catalog.schemas import Quantity
from app.modules.household import pantry
from app.modules.planning.aisles import Aisle, find_aisle
from app.modules.planning.gathering import Line, make_lines
from app.modules.planning.models import AtHome, ShoppingList
from app.modules.planning.schemas import ListName, Servings
from app.modules.planning.shopping import create_list, store_lines

MOST_RECIPES = 30


class BasketRecipe(BaseModel):
    """A recipe, and for how many people."""

    model_config = ConfigDict(extra="forbid")

    slug: Annotated[str, Field(max_length=200)]
    servings: Servings | None = None


class Basket(BaseModel):
    """What the person pushed in, in order."""

    model_config = ConfigDict(extra="forbid")

    recipes: Annotated[list[BasketRecipe], Field(min_length=1, max_length=MOST_RECIPES)]
    use_pantry: bool = Field(True, description="Take away what the pantry of the person has.")


class BasketList(Basket):
    """A basket to keep as a shopping list."""

    name: ListName


class BasketDish(BaseModel):
    """A recipe of the basket, as the list names it."""

    slug: str
    title: str
    servings: int | None


class BasketLine(BaseModel):
    """One thing to buy."""

    name: str
    quantity: Quantity | None
    unit: str | None
    sources: list[str]
    at_home: AtHome | None = Field(description="Probably there already: to check, not to buy.")
    aisle: Aisle


class BasketAnswer(BaseModel):
    """The dishes, and the lines in the order of the shop."""

    dishes: list[BasketDish]
    lines: list[BasketLine]
    gone: list[str] = Field(description="Recipes that are no longer public.")


Meals = list[tuple[int | None, str, RecipeVersion]]


def _read(db: Session, basket: Basket) -> Meals:
    rows = db.execute(
        select(Recipe.slug, RecipeVersion)
        .join(RecipeVersion, RecipeVersion.id == Recipe.published_version_id)
        .where(Recipe.slug.in_([one.slug for one in basket.recipes]), is_public())
        .options(selectinload(RecipeVersion.ingredients))
    )
    found = {row[0]: row[1] for row in rows}
    return [
        (_servings(one, found[one.slug]), one.slug, found[one.slug])
        for one in basket.recipes
        if one.slug in found
    ]


def _servings(wanted: BasketRecipe, version: RecipeVersion) -> int | None:
    # A recipe that does not say how many it serves is bought as written.
    return (wanted.servings or version.servings) if version.servings else None


def _gather(db: Session, meals: Meals, basket: Basket, user_id: UUID | None) -> list[Line]:
    items = pantry.list_items(db, user_id) if user_id and basket.use_pantry else []
    return make_lines(
        [(servings, version) for servings, _, version in meals],
        [item for item in items if not pantry.is_past(item)],
    )


def fill_basket(db: Session, basket: Basket, user_id: UUID | None) -> BasketAnswer:
    """Add up the recipes, and sort the lines by aisle."""
    meals = _read(db, basket)
    order = list(Aisle)
    lines = [
        BasketLine(
            name=line.name,
            quantity=line.amount.quantity if line.amount else None,
            unit=line.amount.unit if line.amount else None,
            sources=line.sources,
            at_home=line.at_home,
            aisle=find_aisle(line.name),
        )
        for line in _gather(db, meals, basket, user_id)
    ]
    here = {slug for _, slug, _ in meals}
    return BasketAnswer(
        dishes=[
            BasketDish(slug=slug, title=version.title, servings=servings)
            for servings, slug, version in meals
        ],
        lines=sorted(lines, key=lambda line: (order.index(line.aisle), line.name.lower())),
        gone=[one.slug for one in basket.recipes if one.slug not in here],
    )


def keep_basket(db: Session, user_id: UUID, basket: BasketList) -> ShoppingList:
    """Turn a basket into a shopping list of the person."""
    meals = _read(db, basket)
    if not meals:
        raise ApiError(409, "basket_empty", "None of these recipes can be read any more.")
    shopping = create_list(db, user_id, basket.name)
    store_lines(db, shopping, _gather(db, meals, basket, user_id))
    return shopping


def write_amount(quantity: Decimal | None, unit: str | None) -> str:
    """Write an amount for a list: "1.5 kg", "3", or nothing."""
    if quantity is None:
        return ""
    number = f"{quantity.normalize():f}"
    return f"{number} {unit}" if unit else number
