"""Browse the catalog by country, by term and by ingredient."""

from typing import Any

from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

from app.core.errors import ApiError
from app.modules.catalog.models import (
    Country,
    Ingredient,
    Recipe,
    RecipeCountry,
    RecipeIngredient,
    RecipeTerm,
    Term,
    TermKind,
)
from app.modules.catalog.reading import is_public
from app.modules.catalog.schemas import (
    CountryDetail,
    CountryItem,
    IngredientName,
    TermCount,
)


def _public_versions() -> Select[Any]:
    return select(Recipe.published_version_id).where(is_public())


def _count_by_country() -> Select[str, str, str, Any]:
    counts = (
        select(RecipeCountry.country_code, func.count().label("recipes"))
        .where(RecipeCountry.version_id.in_(_public_versions()))
        .group_by(RecipeCountry.country_code)
        .subquery()
    )
    return select(
        Country.code,
        Country.name,
        Country.continent,
        func.coalesce(counts.c.recipes, 0).label("recipe_count"),
    ).outerjoin(counts, counts.c.country_code == Country.code)


def list_countries(db: Session) -> list[CountryItem]:
    """Return every country, those without recipes too."""
    rows = db.execute(_count_by_country().order_by(Country.name))
    return [CountryItem.model_validate(row) for row in rows]


def get_country(db: Session, code: str) -> CountryDetail:
    """Return a country, with the regions, cuisines and specialties of its recipes."""
    row = db.execute(_count_by_country().where(Country.code == code)).one_or_none()
    if row is None:
        raise ApiError(404, "not_found", "This country is not in the atlas.")
    country = CountryItem.model_validate(row)
    return CountryDetail(**country.model_dump(), terms=list_terms(db, country=code))


def list_terms(
    db: Session, *, country: str | None = None, kind: TermKind | None = None
) -> list[TermCount]:
    """Return the terms that lead to at least one recipe."""
    counts = (
        select(Term.kind, Term.slug, Term.name, func.count().label("recipe_count"))
        .join(RecipeTerm, RecipeTerm.term_id == Term.id)
        .where(RecipeTerm.version_id.in_(_public_versions()))
        .group_by(Term.id)
        .order_by(Term.name)
    )
    if kind:
        counts = counts.where(Term.kind == kind)
    if country:
        in_country = select(RecipeCountry.version_id).where(RecipeCountry.country_code == country)
        counts = counts.where(RecipeTerm.version_id.in_(in_country))
    return [TermCount.model_validate(row) for row in db.execute(counts)]


def list_ingredients(db: Session) -> list[IngredientName]:
    """Return the ingredients that lead to at least one recipe."""
    used = select(RecipeIngredient.ingredient_id).where(
        RecipeIngredient.version_id.in_(_public_versions())
    )
    rows = db.execute(
        select(Ingredient.slug, Ingredient.name)
        .where(Ingredient.id.in_(used))
        .order_by(Ingredient.name)
    )
    return [IngredientName.model_validate(row) for row in rows]
