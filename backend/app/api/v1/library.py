"""Favorites and collections of the signed-in person."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query

from app.api.v1.dependencies import CurrentUser, Db
from app.api.v1.token_access import HouseholdReader, HouseholdWriter
from app.modules.library import service
from app.modules.library.models import Collection
from app.modules.library.schemas import (
    CollectionList,
    CollectionName,
    CollectionPage,
    CollectionSummary,
    KeptRecipes,
    KeptState,
)

router = APIRouter(prefix="/me", tags=["library"])

Cursor = Annotated[str | None, Query(max_length=300)]


def _own_collection(collection_id: UUID, user: CurrentUser, db: Db) -> Collection:
    return service.find_collection(db, user.id, collection_id)


OwnCollection = Annotated[Collection, Depends(_own_collection)]


@router.get("/kept/{slug}", operation_id="getKept")
def get_kept(slug: str, user: CurrentUser, db: Db) -> KeptState:
    """Tell where the person keeps this recipe."""
    return service.describe_kept(db, user.id, slug)


@router.get("/favorites", operation_id="listFavorites")
def list_favorites(user: HouseholdReader, db: Db, cursor: Cursor = None) -> KeptRecipes:
    """List the favorites."""
    return service.list_favorites(db, user.id, cursor)


@router.put("/favorites/{slug}", operation_id="addFavorite", status_code=204)
def add_favorite(slug: str, user: HouseholdWriter, db: Db) -> None:
    """Keep a recipe."""
    service.add_favorite(db, user.id, slug)


@router.delete("/favorites/{slug}", operation_id="removeFavorite", status_code=204)
def remove_favorite(slug: str, user: CurrentUser, db: Db) -> None:
    """Stop keeping a recipe."""
    service.remove_favorite(db, user.id, slug)


@router.get("/collections", operation_id="listCollections")
def list_collections(user: CurrentUser, db: Db) -> CollectionList:
    """List the collections."""
    return CollectionList(items=service.list_collections(db, user.id))


@router.post("/collections", operation_id="createCollection", status_code=201)
def create_collection(body: CollectionName, user: CurrentUser, db: Db) -> CollectionSummary:
    """Start an empty collection."""
    return service.create_collection(db, user.id, body.name)


@router.get("/collections/{collection_id}", operation_id="getCollection")
def get_collection(collection: OwnCollection, db: Db, cursor: Cursor = None) -> CollectionPage:
    """Return a collection with its recipes."""
    return service.open_collection(db, collection, cursor)


@router.patch("/collections/{collection_id}", operation_id="renameCollection", status_code=204)
def rename_collection(body: CollectionName, collection: OwnCollection, db: Db) -> None:
    """Rename a collection."""
    service.rename_collection(db, collection, body.name)


@router.delete("/collections/{collection_id}", operation_id="deleteCollection", status_code=204)
def delete_collection(collection: OwnCollection, db: Db) -> None:
    """Delete a collection. Its recipes stay in the atlas."""
    db.delete(collection)


@router.put(
    "/collections/{collection_id}/recipes/{slug}", operation_id="addToCollection", status_code=204
)
def add_recipe(slug: str, collection: OwnCollection, db: Db) -> None:
    """Put a recipe in a collection."""
    service.add_to_collection(db, collection, slug)


@router.delete(
    "/collections/{collection_id}/recipes/{slug}",
    operation_id="removeFromCollection",
    status_code=204,
)
def remove_recipe(slug: str, collection: OwnCollection, db: Db) -> None:
    """Take a recipe out of a collection."""
    service.remove_from_collection(db, collection, slug)
