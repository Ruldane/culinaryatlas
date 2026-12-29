"""Keep what kind of dish a recipe is, so that a reader can ask for desserts only."""

from alembic import op

revision = "0021"
down_revision = "0020"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        "ALTER TABLE recipe_versions ADD COLUMN course text CONSTRAINT ck_recipe_versions_course "
        "CHECK (course IN ('breakfast', 'starter', 'soup', 'main', 'side', 'bread', 'dessert', "
        "'sauce', 'drink'))"
    )


def downgrade() -> None:
    op.execute("UPDATE recipe_versions SET estimated = array_remove(estimated, 'course')")
    op.execute("ALTER TABLE recipe_versions DROP COLUMN course")
