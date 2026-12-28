"""Write recipes: new versions, publication and retraction."""

import secrets
from typing import Any
from uuid import UUID

from pydantic import AnyUrl, BaseModel
from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.core.errors import ApiError
from app.modules.catalog.content import RecipeContent, TermName
from app.modules.catalog.ingredient_names import common_name, ingredient_key
from app.modules.catalog.models import (
    Ingredient,
    Origin,
    Recipe,
    RecipeCountry,
    RecipeIngredient,
    RecipePhoto,
    RecipeSource,
    RecipeStep,
    RecipeTerm,
    RecipeVersion,
    Term,
)
from app.modules.catalog.names import slugify
from app.modules.catalog.search_index import ask_for_vectors, index_recipes
from app.modules.media.models import MediaAsset, MediaStatus

# Stored in their own tables.
PARTS = {"countries", "terms", "ingredients", "steps", "source", "photo"}


def create_recipe(db: Session, title: str, owner_id: UUID | None) -> Recipe:
    """Create a recipe without content."""
    recipe = Recipe(slug=_free_address(db, title), owner_id=owner_id)
    db.add(recipe)
    db.flush()
    return recipe


def _free_address(db: Session, title: str, recipe_id: UUID | None = None) -> str:
    """Make an address from a title, longer when another recipe already has it."""
    slug = slugify(title) or "recipe"
    holder = db.scalar(select(Recipe.id).where(Recipe.slug == slug))
    return slug if holder in (None, recipe_id) else f"{slug}-{secrets.token_hex(3)}"


def add_version(
    db: Session,
    recipe: Recipe,
    content: RecipeContent,
    origin: Origin,
    parent_version_id: UUID | None = None,
) -> RecipeVersion:
    """Store new content beside the published one, which readers keep seeing."""
    if origin is Origin.IMPORTED and content.source is None:
        raise ValueError("an imported recipe needs its source")
    if origin is Origin.USER and content.source is not None:
        raise ValueError("only an import, or an adaptation of one, has a source")
    # The lock makes two saves at the same time take two different numbers.
    db.execute(select(Recipe.id).where(Recipe.id == recipe.id).with_for_update())
    latest = db.scalar(
        select(func.max(RecipeVersion.revision)).where(RecipeVersion.recipe_id == recipe.id)
    )
    version = RecipeVersion(
        recipe_id=recipe.id,
        revision=(latest or 0) + 1,
        origin=origin,
        parent_version_id=parent_version_id,
        **content.model_dump(exclude=PARTS),
    )
    db.add(version)
    db.flush()
    _add_parts(db, version.id, content)
    db.flush()
    return version


def _add_parts(db: Session, version_id: UUID, content: RecipeContent) -> None:
    for position, line in enumerate(content.ingredients, start=1):
        db.add(
            RecipeIngredient(
                version_id=version_id,
                position=position,
                ingredient_id=_find_ingredient(db, line.ingredient or line.name),
                text=line.full_text(),
                **line.model_dump(exclude={"ingredient", "text"}),
            )
        )
    for position, step in enumerate(content.steps, start=1):
        db.add(RecipeStep(version_id=version_id, position=position, **step.model_dump()))
    for position, code in enumerate(dict.fromkeys(content.countries), start=1):
        db.add(RecipeCountry(version_id=version_id, country_code=code, position=position))
    for term_id in {_find_term(db, term) for term in content.terms}:
        db.add(RecipeTerm(version_id=version_id, term_id=term_id))
    if content.photo:
        if db.get_one(MediaAsset, content.photo.media_id).status != MediaStatus.READY:
            raise ApiError(409, "photo_not_ready", "The photo is still being prepared.")
        db.add(RecipePhoto(version_id=version_id, **_plain(content.photo)))
    if content.source:
        db.add(RecipeSource(version_id=version_id, **_plain(content.source)))


def _plain(part: BaseModel) -> dict[str, Any]:
    """Return the values of a part, with its addresses as text."""
    return {
        name: str(value) if isinstance(value, AnyUrl) else value
        for name, value in part.model_dump().items()
    }


def _find_ingredient(db: Session, name: str) -> UUID:
    slugs = (slugify(name), ingredient_key(name))
    known = db.scalar(select(Ingredient.id).where(Ingredient.slug.in_(slugs)))
    if known:
        return known
    values = {"slug": slugs[1], "name": common_name(name)}
    db.execute(insert(Ingredient).values(values).on_conflict_do_nothing())
    return db.scalars(select(Ingredient.id).where(Ingredient.slug == slugs[1])).one()


def _find_term(db: Session, term: TermName) -> UUID:
    slug = slugify(term.name)
    db.execute(
        insert(Term)
        .values(slug=slug, name=term.name, kind=term.kind, country_code=term.country)
        .on_conflict_do_nothing()
    )
    return db.scalars(select(Term.id).where(Term.slug == slug)).one()


def publish(db: Session, recipe: Recipe, version: RecipeVersion) -> None:
    """Show a version to the readers. They see the old one or the new one, never a mix."""
    if version.recipe_id != recipe.id:
        raise ValueError("this version belongs to another recipe")
    recipe.published_version_id = version.id
    if recipe.published_at is None:
        # The address follows the title until readers know it, and never changes afterwards.
        recipe.slug = _free_address(db, version.title, recipe.id)
        recipe.published_at = func.now()
    db.flush()
    index_recipes(db, recipe.id)
    ask_for_vectors(db, recipe.id)


def retract(db: Session, recipe: Recipe) -> None:
    """Hide a recipe from everyone, at once."""
    recipe.retracted_at = func.now()
    db.flush()


def restore(db: Session, recipe: Recipe) -> None:
    """Show a hidden recipe again."""
    recipe.retracted_at = None
    db.flush()
