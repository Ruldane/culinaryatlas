"""Recipe catalog: countries, terms, ingredients, recipes and their versions."""

import json
from pathlib import Path

import sqlalchemy as sa

from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None

NOW = sa.text("now()")
UUID7 = sa.text("uuidv7()")
MOMENT = sa.DateTime(timezone=True)
# ISO 3166 codes and English names, from the MIT-licensed countries-list package 3.4.1.
COUNTRIES = Path(__file__).resolve().parents[1] / "data" / "countries.json"


def text(name: str, required: bool = True) -> sa.Column:
    return sa.Column(name, sa.Text, nullable=not required)


def primary_id() -> sa.Column:
    return sa.Column("id", sa.Uuid, server_default=UUID7, nullable=False)


def foreign_key(
    table: str, column: str, target: str, ondelete: str | None = None
) -> sa.ForeignKeyConstraint:
    name = f"fk_{table}_{column}"
    return sa.ForeignKeyConstraint([column], [target], name=name, ondelete=ondelete)


def create_part(table: str, *columns: sa.schema.SchemaItem, key: str = "position") -> None:
    """Create a table whose rows belong to one version."""
    keys = ["version_id", key] if key else ["version_id"]
    op.create_table(
        table,
        sa.Column("version_id", sa.Uuid, nullable=False),
        *columns,
        sa.PrimaryKeyConstraint(*keys, name=f"pk_{table}"),
        foreign_key(table, "version_id", "recipe_versions.id", "CASCADE"),
    )


def upgrade() -> None:
    countries = op.create_table(
        "countries",
        text("code"),
        text("name"),
        text("continent"),
        sa.PrimaryKeyConstraint("code", name="pk_countries"),
    )
    op.bulk_insert(countries, json.loads(COUNTRIES.read_text(encoding="utf-8")))
    op.create_table(
        "terms",
        primary_id(),
        text("kind"),
        text("slug"),
        text("name"),
        text("country_code", required=False),
        sa.PrimaryKeyConstraint("id", name="pk_terms"),
        sa.UniqueConstraint("slug", name="uq_terms_slug"),
        foreign_key("terms", "country_code", "countries.code"),
        sa.CheckConstraint("kind IN ('cuisine', 'region', 'specialty')", name="ck_terms_kind"),
        sa.CheckConstraint(
            "kind <> 'region' OR country_code IS NOT NULL", name="ck_terms_region_country"
        ),
    )
    op.create_index("ix_terms_country_code", "terms", ["country_code"])
    op.create_table(
        "ingredients",
        primary_id(),
        text("slug"),
        text("name"),
        sa.PrimaryKeyConstraint("id", name="pk_ingredients"),
        sa.UniqueConstraint("slug", name="uq_ingredients_slug"),
    )
    create_recipes()
    create_versions()
    create_parts()


def create_recipes() -> None:
    op.create_table(
        "recipes",
        primary_id(),
        text("slug"),
        sa.Column("owner_id", sa.Uuid),
        sa.Column("published_version_id", sa.Uuid),
        sa.Column("published_at", MOMENT),
        sa.Column("retracted_at", MOMENT),
        sa.Column("created_at", MOMENT, server_default=NOW, nullable=False),
        sa.PrimaryKeyConstraint("id", name="pk_recipes"),
        sa.UniqueConstraint("slug", name="uq_recipes_slug"),
        sa.UniqueConstraint("published_version_id", name="uq_recipes_published_version_id"),
        foreign_key("recipes", "owner_id", "users.id", "SET NULL"),
    )
    op.create_index("ix_recipes_owner_id", "recipes", ["owner_id"])
    op.create_index(
        "ix_recipes_public",
        "recipes",
        [sa.text("published_at DESC"), sa.text("id DESC")],
        postgresql_where=sa.text("published_version_id IS NOT NULL AND retracted_at IS NULL"),
    )


def create_versions() -> None:
    op.create_table(
        "recipe_versions",
        primary_id(),
        sa.Column("recipe_id", sa.Uuid, nullable=False),
        sa.Column("revision", sa.Integer, nullable=False),
        text("origin"),
        sa.Column("language", sa.Text, server_default="en", nullable=False),
        text("title"),
        text("description"),
        sa.Column("servings", sa.Integer),
        sa.Column("prep_minutes", sa.Integer),
        sa.Column("cook_minutes", sa.Integer),
        sa.Column("total_minutes", sa.Integer),
        text("difficulty", required=False),
        sa.Column("created_at", MOMENT, server_default=NOW, nullable=False),
        sa.PrimaryKeyConstraint("id", name="pk_recipe_versions"),
        sa.UniqueConstraint("recipe_id", "revision", name="uq_recipe_versions_recipe_id_revision"),
        foreign_key("recipe_versions", "recipe_id", "recipes.id", "CASCADE"),
        sa.CheckConstraint(
            "origin IN ('user', 'imported', 'ai')", name="ck_recipe_versions_origin"
        ),
        sa.CheckConstraint(
            "difficulty IN ('easy', 'medium', 'hard')", name="ck_recipe_versions_difficulty"
        ),
        sa.CheckConstraint("servings > 0", name="ck_recipe_versions_servings"),
    )
    op.create_foreign_key(
        "fk_recipes_published_version_id",
        "recipes",
        "recipe_versions",
        ["published_version_id"],
        ["id"],
    )


def create_parts() -> None:
    create_part(
        "recipe_ingredients",
        sa.Column("position", sa.Integer, nullable=False),
        sa.Column("ingredient_id", sa.Uuid),
        text("section", required=False),
        sa.Column("quantity", sa.Numeric),
        sa.Column("quantity_max", sa.Numeric),
        text("unit", required=False),
        text("name"),
        text("note", required=False),
        text("text"),
        foreign_key("recipe_ingredients", "ingredient_id", "ingredients.id"),
        sa.CheckConstraint("quantity > 0", name="ck_recipe_ingredients_quantity"),
        sa.CheckConstraint("quantity_max > quantity", name="ck_recipe_ingredients_quantity_max"),
        sa.CheckConstraint(
            "unit IS NULL OR quantity IS NOT NULL", name="ck_recipe_ingredients_unit"
        ),
    )
    op.create_index("ix_recipe_ingredients_ingredient_id", "recipe_ingredients", ["ingredient_id"])
    create_part(
        "recipe_steps",
        sa.Column("position", sa.Integer, nullable=False),
        text("instruction"),
        sa.Column("duration_seconds", sa.Integer),
        sa.CheckConstraint("duration_seconds > 0", name="ck_recipe_steps_duration"),
    )
    create_part(
        "recipe_sources",
        *(text(name) for name in ("title", "url", "attribution", "license", "license_url")),
        text("revision", required=False),
        sa.Column("retrieved_at", MOMENT, nullable=False),
        text("changes", required=False),
        key="",
    )
    create_part(
        "recipe_countries",
        text("country_code"),
        sa.Column("position", sa.Integer, nullable=False),
        foreign_key("recipe_countries", "country_code", "countries.code"),
        key="country_code",
    )
    op.create_index("ix_recipe_countries_country_code", "recipe_countries", ["country_code"])
    create_part(
        "recipe_terms",
        sa.Column("term_id", sa.Uuid, nullable=False),
        foreign_key("recipe_terms", "term_id", "terms.id"),
        key="term_id",
    )
    op.create_index("ix_recipe_terms_term_id", "recipe_terms", ["term_id"])


def downgrade() -> None:
    op.drop_constraint("fk_recipes_published_version_id", "recipes")
    for table in ("terms", "countries", "sources", "steps", "ingredients", "versions"):
        op.drop_table(f"recipe_{table}")
    for table in ("recipes", "ingredients", "terms", "countries"):
        op.drop_table(table)
