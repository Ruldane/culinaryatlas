"""Public catalog."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, Request

from app.api.v1.dependencies import Db, Limiter, client_address
from app.api.v1.token_access import read_recipes
from app.modules.catalog import atlas, reading
from app.modules.catalog.models import TermKind
from app.modules.catalog.schemas import (
    CountryDetail,
    CountryList,
    IngredientNames,
    RecipeDetail,
    RecipeList,
    TermList,
)
from app.modules.catalog.search import RecipeFilters, search_recipes

# Open to everyone. A program that shows a token must still show a valid one.
router = APIRouter(tags=["catalog"], dependencies=[Depends(read_recipes)])


@router.get("/recipes", operation_id="listRecipes")
def list_recipes(
    filters: Annotated[RecipeFilters, Query()], request: Request, db: Db, limiter: Limiter
) -> RecipeList:
    """Search the published recipes. Without words, the newest come first."""
    if filters.query:
        limiter.hit("search", client_address(request), limit=240, seconds=60)
    return search_recipes(db, filters)


@router.get("/recipes/{slug}", operation_id="getRecipe")
def get_recipe(slug: str, db: Db) -> RecipeDetail:
    """Return a published recipe, with its origin and its credits."""
    return reading.get_recipe(db, slug)


@router.get("/countries", operation_id="listCountries")
def list_countries(db: Db) -> CountryList:
    """Return every country with the number of its recipes, which can be zero."""
    return CountryList(items=atlas.list_countries(db))


@router.get("/countries/{code}", operation_id="getCountry")
def get_country(code: str, db: Db) -> CountryDetail:
    """Return a country, with the regions, cuisines and specialties of its recipes."""
    return atlas.get_country(db, code)


@router.get("/cuisines", operation_id="listCuisines")
def list_cuisines(db: Db) -> TermList:
    """Return the cuisines in use."""
    return TermList(items=atlas.list_terms(db, kind=TermKind.CUISINE))


@router.get("/regions", operation_id="listRegions")
def list_regions(db: Db) -> TermList:
    """Return the regions in use."""
    return TermList(items=atlas.list_terms(db, kind=TermKind.REGION))


@router.get("/specialties", operation_id="listSpecialties")
def list_specialties(db: Db) -> TermList:
    """Return the specialties in use."""
    return TermList(items=atlas.list_terms(db, kind=TermKind.SPECIALTY))


@router.get("/ingredients", operation_id="listIngredients")
def list_ingredients(db: Db) -> IngredientNames:
    """Return the ingredients in use, for the filter."""
    return IngredientNames(items=atlas.list_ingredients(db))
