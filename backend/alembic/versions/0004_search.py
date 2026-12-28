"""Search index of the published recipes."""

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS unaccent")
    # English stems, without accents: "Crêpes", "crepe" and "CREPES" are the same word.
    op.execute("CREATE TEXT SEARCH CONFIGURATION culinary (COPY = english)")
    op.execute(
        "ALTER TEXT SEARCH CONFIGURATION culinary ALTER MAPPING FOR "
        "hword, hword_part, word WITH unaccent, english_stem"
    )
    op.create_table(
        "recipe_search",
        sa.Column("recipe_id", sa.Uuid, nullable=False),
        sa.Column("document", postgresql.TSVECTOR, nullable=False),
        sa.Column("names", sa.Text, nullable=False),
        sa.PrimaryKeyConstraint("recipe_id", name="pk_recipe_search"),
        sa.ForeignKeyConstraint(
            ["recipe_id"], ["recipes.id"], name="fk_recipe_search_recipe_id", ondelete="CASCADE"
        ),
    )
    op.create_index(
        "ix_recipe_search_document", "recipe_search", ["document"], postgresql_using="gin"
    )


def downgrade() -> None:
    op.drop_table("recipe_search")
    op.execute("DROP TEXT SEARCH CONFIGURATION culinary")
    op.execute("DROP EXTENSION unaccent")
