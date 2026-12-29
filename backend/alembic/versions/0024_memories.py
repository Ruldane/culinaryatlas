"""The search for the dish of a memory."""

from alembic import op

revision = "0024"
down_revision = "0023"
branch_labels = None
depends_on = None

NAME = "ck_kitchen_requests_kind"


def upgrade() -> None:
    op.execute(f"ALTER TABLE kitchen_requests DROP CONSTRAINT {NAME}")
    op.execute(
        f"ALTER TABLE kitchen_requests ADD CONSTRAINT {NAME} "
        "CHECK (kind IN ('photo', 'story', 'rescue', 'memory'))"
    )


def downgrade() -> None:
    op.execute("DELETE FROM kitchen_requests WHERE kind = 'memory'")
    op.execute(f"ALTER TABLE kitchen_requests DROP CONSTRAINT {NAME}")
    op.execute(
        f"ALTER TABLE kitchen_requests ADD CONSTRAINT {NAME} "
        "CHECK (kind IN ('photo', 'story', 'rescue'))"
    )
