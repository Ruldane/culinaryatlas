"""Tables of the catalog. A recipe points to the version that readers see."""

from datetime import datetime
from decimal import Decimal
from enum import StrEnum
from uuid import UUID

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Index,
    Numeric,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import ARRAY, TSVECTOR
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.orm import Base
from app.modules.accounts.models import User
from app.modules.media.models import MediaAsset


class Origin(StrEnum):
    """Where a version comes from. The server decides it and readers always see it."""

    USER = "user"
    IMPORTED = "imported"
    AI = "ai"


class TermKind(StrEnum):
    """Ways to group recipes, beside the countries."""

    CUISINE = "cuisine"
    REGION = "region"
    SPECIALTY = "specialty"


class Country(Base):
    """Reference data, filled by the migrations."""

    __tablename__ = "countries"

    code: Mapped[str] = mapped_column(primary_key=True)
    name: Mapped[str]
    continent: Mapped[str]


class Term(Base):
    """A cuisine, a region or a specialty. It belongs to at most one country."""

    __tablename__ = "terms"
    __table_args__ = (
        CheckConstraint("kind IN ('cuisine', 'region', 'specialty')", name="kind"),
        CheckConstraint("kind <> 'region' OR country_code IS NOT NULL", name="region_country"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("uuidv7()"))
    kind: Mapped[str]
    slug: Mapped[str] = mapped_column(unique=True)
    name: Mapped[str]
    country_code: Mapped[str | None] = mapped_column(ForeignKey(Country.code), index=True)


class Ingredient(Base):
    """One thing to buy, whatever its name in each recipe."""

    __tablename__ = "ingredients"

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("uuidv7()"))
    slug: Mapped[str] = mapped_column(unique=True)
    name: Mapped[str]


class Recipe(Base):
    """The lasting identity of a recipe. Readers see it when it has a published version."""

    __tablename__ = "recipes"
    __table_args__ = (
        Index(
            "ix_recipes_public",
            text("published_at DESC"),
            text("id DESC"),
            postgresql_where=text("published_version_id IS NOT NULL AND retracted_at IS NULL"),
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("uuidv7()"))
    slug: Mapped[str] = mapped_column(unique=True)
    owner_id: Mapped[UUID | None] = mapped_column(
        ForeignKey(User.id, ondelete="SET NULL"), index=True
    )
    published_version_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("recipe_versions.id", use_alter=True), unique=True
    )
    published_at: Mapped[datetime | None]
    retracted_at: Mapped[datetime | None]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


COURSES = (
    "breakfast",
    "starter",
    "soup",
    "main",
    "side",
    "bread",
    "dessert",
    "sauce",
    "drink",
)


class RecipeVersion(Base):
    """The content of a recipe at one moment. Its words never change after publication."""

    __tablename__ = "recipe_versions"
    __table_args__ = (
        UniqueConstraint("recipe_id", "revision"),
        CheckConstraint("origin IN ('user', 'imported', 'ai')", name="origin"),
        CheckConstraint("difficulty IN ('easy', 'medium', 'hard')", name="difficulty"),
        CheckConstraint(f"course IN {COURSES}", name="course"),
        CheckConstraint("servings > 0", name="servings"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("uuidv7()"))
    recipe_id: Mapped[UUID] = mapped_column(ForeignKey(Recipe.id, ondelete="CASCADE"))
    revision: Mapped[int]
    origin: Mapped[str]
    language: Mapped[str] = mapped_column(server_default="en")
    title: Mapped[str]
    description: Mapped[str]
    # Many imported recipes do not say these. An AI then estimates them, and `estimated` says so.
    servings: Mapped[int | None]
    prep_minutes: Mapped[int | None]
    cook_minutes: Mapped[int | None]
    total_minutes: Mapped[int | None]
    difficulty: Mapped[str | None]
    # What kind of dish it is, to choose among many.
    course: Mapped[str | None]
    # Among servings, time, difficulty and course.
    estimated: Mapped[list[str]] = mapped_column(ARRAY(Text), server_default=text("'{}'"))
    # The version that this one adapts.
    parent_version_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("recipe_versions.id", ondelete="SET NULL"), index=True
    )
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())

    ingredients: Mapped[list["RecipeIngredient"]] = relationship(
        order_by="RecipeIngredient.position"
    )
    steps: Mapped[list["RecipeStep"]] = relationship(order_by="RecipeStep.position")
    countries: Mapped[list[Country]] = relationship(
        secondary="recipe_countries", order_by="RecipeCountry.position"
    )
    terms: Mapped[list[Term]] = relationship(secondary="recipe_terms", order_by=Term.name)
    source: Mapped["RecipeSource | None"] = relationship()
    photo: Mapped["RecipePhoto | None"] = relationship()


def _version_key() -> Mapped[UUID]:
    return mapped_column(ForeignKey(RecipeVersion.id, ondelete="CASCADE"), primary_key=True)


class RecipeIngredient(Base):
    """One line of the list. Without a quantity, the text is all there is to show."""

    __tablename__ = "recipe_ingredients"
    __table_args__ = (
        CheckConstraint("quantity > 0", name="quantity"),
        CheckConstraint("quantity_max > quantity", name="quantity_max"),
        CheckConstraint("unit IS NULL OR quantity IS NOT NULL", name="unit"),
    )

    version_id: Mapped[UUID] = _version_key()
    position: Mapped[int] = mapped_column(primary_key=True, autoincrement=False)
    ingredient_id: Mapped[UUID | None] = mapped_column(ForeignKey(Ingredient.id), index=True)
    section: Mapped[str | None]
    quantity: Mapped[Decimal | None] = mapped_column(Numeric)
    quantity_max: Mapped[Decimal | None] = mapped_column(Numeric)
    unit: Mapped[str | None]
    name: Mapped[str]
    note: Mapped[str | None]
    text: Mapped[str]


class RecipeStep(Base):
    """One step of the method. A duration offers a timer."""

    __tablename__ = "recipe_steps"
    __table_args__ = (CheckConstraint("duration_seconds > 0", name="duration"),)

    version_id: Mapped[UUID] = _version_key()
    position: Mapped[int] = mapped_column(primary_key=True, autoincrement=False)
    instruction: Mapped[str]
    duration_seconds: Mapped[int | None]


class RecipeSource(Base):
    """Credits of an imported version, as its license requires."""

    __tablename__ = "recipe_sources"

    version_id: Mapped[UUID] = _version_key()
    title: Mapped[str]
    url: Mapped[str]
    attribution: Mapped[str]
    license: Mapped[str]
    license_url: Mapped[str]
    revision: Mapped[str | None]
    retrieved_at: Mapped[datetime]
    changes: Mapped[str | None]


class RecipePhoto(Base):
    """The photo of a version, with its description and its rights."""

    __tablename__ = "recipe_photos"
    __table_args__ = (
        CheckConstraint("rights IN ('own', 'licensed')", name="rights"),
        CheckConstraint(
            "rights = 'own' OR attribution IS NOT NULL "
            "AND license IS NOT NULL AND license_url IS NOT NULL",
            name="credits",
        ),
    )

    version_id: Mapped[UUID] = _version_key()
    media_id: Mapped[UUID] = mapped_column(ForeignKey(MediaAsset.id), index=True)
    alt_text: Mapped[str]
    rights: Mapped[str]
    attribution: Mapped[str | None]
    license: Mapped[str | None]
    license_url: Mapped[str | None]
    source_url: Mapped[str | None]


class RecipeCountry(Base):
    """A dish can belong to several countries. The first one gives its plate."""

    __tablename__ = "recipe_countries"

    version_id: Mapped[UUID] = _version_key()
    country_code: Mapped[str] = mapped_column(
        ForeignKey(Country.code), primary_key=True, index=True
    )
    position: Mapped[int]


class RecipeTerm(Base):
    """A dish can belong to several cuisines, regions and specialties."""

    __tablename__ = "recipe_terms"

    version_id: Mapped[UUID] = _version_key()
    term_id: Mapped[UUID] = mapped_column(ForeignKey(Term.id), primary_key=True, index=True)


class RecipeSearch(Base):
    """Words of a published recipe. Hidden recipes may stay here: queries leave them out."""

    __tablename__ = "recipe_search"
    __table_args__ = (
        Index(None, "document", postgresql_using="gin"),
        Index(None, "foods", postgresql_using="gin"),
        Index(None, "names", postgresql_using="gin", postgresql_ops={"names": "gin_trgm_ops"}),
    )

    recipe_id: Mapped[UUID] = mapped_column(
        ForeignKey(Recipe.id, ondelete="CASCADE"), primary_key=True
    )
    document: Mapped[str] = mapped_column(TSVECTOR)
    names: Mapped[str]
    # What the ingredient lines say, as `foods.py` reads them.
    foods: Mapped[list[str]] = mapped_column(ARRAY(Text), server_default=text("'{}'"))
    words: Mapped[list[str]] = mapped_column(ARRAY(Text), server_default=text("'{}'"))
    groups: Mapped[list[str]] = mapped_column(ARRAY(Text), server_default=text("'{}'"))
