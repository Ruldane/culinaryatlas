"""The meals and the shopping lists of the signed-in person."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query

from app.api.v1.dependencies import CurrentUser, Db
from app.api.v1.token_access import HouseholdReader, HouseholdWriter
from app.modules.planning import plan, shopping
from app.modules.planning.models import MealPlanEntry, ShoppingItem, ShoppingList
from app.modules.planning.schemas import (
    Item,
    ItemChange,
    ListOfLists,
    Meal,
    MealChange,
    MealPlan,
    NewItem,
    NewList,
    NewMeal,
    Period,
    PlanToBuy,
    Shopping,
)

router = APIRouter(prefix="/me", tags=["planning"])


def _own_meal(entry_id: UUID, user: CurrentUser, db: Db) -> MealPlanEntry:
    return plan.find_meal(db, user.id, entry_id)


def _own_list(list_id: UUID, user: CurrentUser, db: Db) -> ShoppingList:
    return shopping.find_list(db, user.id, list_id)


OwnMeal = Annotated[MealPlanEntry, Depends(_own_meal)]
OwnList = Annotated[ShoppingList, Depends(_own_list)]


def _own_item(item_id: UUID, own_list: OwnList, db: Db) -> ShoppingItem:
    return shopping.find_item(db, own_list, item_id)


OwnItem = Annotated[ShoppingItem, Depends(_own_item)]


def _item_to_change(list_id: UUID, item_id: UUID, user: HouseholdWriter, db: Db) -> ShoppingItem:
    return shopping.find_item(db, shopping.find_list(db, user.id, list_id), item_id)


# A token may tick or correct a line. It takes none out.
ItemToChange = Annotated[ShoppingItem, Depends(_item_to_change)]


@router.get("/meal-plan", operation_id="getMealPlan")
def get_meal_plan(period: Annotated[Period, Query()], user: HouseholdReader, db: Db) -> MealPlan:
    """Return the meals of a period, at most 35 days."""
    return MealPlan(items=[plan.describe(*row) for row in plan.read_plan(db, user.id, period)])


@router.post("/meal-plan/entries", operation_id="addMeal", status_code=201)
def add_meal(body: NewMeal, user: HouseholdWriter, db: Db) -> Meal:
    """Plan a recipe."""
    return plan.add_meal(db, user.id, body)


@router.patch("/meal-plan/entries/{entry_id}", operation_id="changeMeal")
def change_meal(body: MealChange, entry: OwnMeal, db: Db) -> Meal:
    """Move a meal, or change its servings."""
    return plan.change_meal(db, entry, body)


@router.delete("/meal-plan/entries/{entry_id}", operation_id="removeMeal", status_code=204)
def remove_meal(entry: OwnMeal, db: Db) -> None:
    """Take a meal out of the plan."""
    db.delete(entry)


@router.get("/shopping-lists", operation_id="listShoppingLists")
def list_shopping_lists(user: HouseholdReader, db: Db) -> ListOfLists:
    """List the shopping lists."""
    return ListOfLists(items=shopping.list_lists(db, user.id))


@router.post("/shopping-lists", operation_id="createShoppingList", status_code=201)
def create_shopping_list(body: NewList, user: CurrentUser, db: Db) -> Shopping:
    """Start an empty list."""
    return shopping.describe(db, shopping.create_list(db, user.id, body.name))


@router.post("/shopping-lists/from-plan", operation_id="shopForPlan", status_code=201)
def shop_for_plan(body: PlanToBuy, user: CurrentUser, db: Db) -> Shopping:
    """Add up the meals of a period, less what the pantry has."""
    return shopping.describe(db, shopping.create_from_plan(db, user.id, body))


@router.get("/shopping-lists/{list_id}", operation_id="getShoppingList")
def get_shopping_list(list_id: UUID, user: HouseholdReader, db: Db) -> Shopping:
    """Return a list with its lines."""
    return shopping.describe(db, shopping.find_list(db, user.id, list_id))


@router.patch("/shopping-lists/{list_id}", operation_id="renameShoppingList", status_code=204)
def rename_shopping_list(body: NewList, own_list: OwnList) -> None:
    """Rename a list."""
    own_list.name = body.name


@router.delete("/shopping-lists/{list_id}", operation_id="deleteShoppingList", status_code=204)
def delete_shopping_list(own_list: OwnList, db: Db) -> None:
    """Delete a list with its lines."""
    db.delete(own_list)


@router.post("/shopping-lists/{list_id}/put-away", operation_id="putAway")
def put_away(own_list: OwnList, db: Db) -> Shopping:
    """Move what was bought to the pantry, and return what is left."""
    shopping.put_away(db, own_list)
    return shopping.describe(db, own_list)


@router.post("/shopping-lists/{list_id}/items", operation_id="addShoppingItem", status_code=201)
def add_shopping_item(body: NewItem, own_list: OwnList, db: Db) -> Item:
    """Add a line by hand."""
    return Item.model_validate(shopping.add_item(db, own_list, body))


@router.patch("/shopping-lists/{list_id}/items/{item_id}", operation_id="changeShoppingItem")
def change_shopping_item(body: ItemChange, item: ItemToChange, db: Db) -> Item:
    """Correct a line, or tick it."""
    return Item.model_validate(shopping.change_item(db, item, body))


@router.delete(
    "/shopping-lists/{list_id}/items/{item_id}",
    operation_id="removeShoppingItem",
    status_code=204,
)
def remove_shopping_item(item: OwnItem, db: Db) -> None:
    """Take a line out."""
    db.delete(item)
