"""One cooking for several meals: the day it is cooked, and where each portion waits."""

from alembic import op

revision = "0034"
down_revision = "0033"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Link the meals of one cooking."""
    op.execute(
        """
        ALTER TABLE meal_plan_entries
            ADD COLUMN batch_id uuid,
            ADD COLUMN cooked_on date,
            ADD COLUMN kept text
                CONSTRAINT ck_meal_plan_entries_kept CHECK (kept IN ('fridge', 'freezer')),
            ADD CONSTRAINT ck_meal_plan_entries_batch CHECK (
                (batch_id IS NULL) = (cooked_on IS NULL)
                AND (kept IS NULL OR batch_id IS NOT NULL)
                AND (cooked_on IS NULL OR cooked_on <= day)
            )
        """
    )
    op.execute("CREATE INDEX ix_meal_plan_entries_batch_id ON meal_plan_entries (batch_id)")


def downgrade() -> None:
    """Forget the link. The meals stay."""
    op.execute(
        "ALTER TABLE meal_plan_entries"
        " DROP COLUMN kept, DROP COLUMN cooked_on, DROP COLUMN batch_id"
    )
