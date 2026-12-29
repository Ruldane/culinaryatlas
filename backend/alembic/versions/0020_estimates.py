"""Keep which facts of a recipe an AI estimated, because the recipe does not say them."""

from alembic import op

revision = "0020"
down_revision = "0019"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("ALTER TABLE recipe_versions ADD COLUMN estimated text[] NOT NULL DEFAULT '{}'")


def downgrade() -> None:
    # Without the column nothing would say that these values are estimates.
    op.execute("UPDATE recipe_versions SET servings = NULL WHERE 'servings' = ANY(estimated)")
    op.execute("UPDATE recipe_versions SET difficulty = NULL WHERE 'difficulty' = ANY(estimated)")
    op.execute(
        "UPDATE recipe_versions SET prep_minutes = NULL, cook_minutes = NULL, total_minutes = NULL "
        "WHERE 'time' = ANY(estimated)"
    )
    op.execute("ALTER TABLE recipe_versions DROP COLUMN estimated")
