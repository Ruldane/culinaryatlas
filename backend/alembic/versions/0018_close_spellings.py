"""Find close spellings with an index: a misspelled word read every recipe before."""

from alembic import op

revision = "0018"
down_revision = "0017"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        "CREATE INDEX ix_recipe_search_names ON recipe_search USING gin (names gin_trgm_ops)"
    )


def downgrade() -> None:
    op.execute("DROP INDEX ix_recipe_search_names")
