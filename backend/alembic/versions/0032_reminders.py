"""What is in the freezer, and which meals were announced the day before."""

from alembic import op

revision = "0032"
down_revision = "0031"
branch_labels = None
depends_on = None

OLD = "uq_pantry_items_user_id_key_unit_expires_on"
NEW = f"{OLD}_frozen"


def upgrade() -> None:
    op.execute("ALTER TABLE pantry_items ADD COLUMN frozen boolean NOT NULL DEFAULT false")
    op.execute(f"ALTER TABLE pantry_items DROP CONSTRAINT {OLD}")
    op.execute(
        f"""
        ALTER TABLE pantry_items ADD CONSTRAINT {NEW}
            UNIQUE NULLS NOT DISTINCT (user_id, key, unit, expires_on, frozen)
        """
    )
    op.execute("ALTER TABLE meal_plan_entries ADD COLUMN reminded_at timestamptz")


def downgrade() -> None:
    op.execute("DELETE FROM notifications WHERE kind = 'reminder'")
    op.execute("ALTER TABLE meal_plan_entries DROP COLUMN reminded_at")
    op.execute(f"ALTER TABLE pantry_items DROP CONSTRAINT {NEW}")
    # Without the freezer, two rows can be the same thing: the first one takes both amounts.
    op.execute(
        """
        UPDATE pantry_items AS kept SET quantity = kept.quantity + gone.quantity
        FROM pantry_items AS gone
        WHERE NOT kept.frozen AND gone.frozen AND kept.user_id = gone.user_id
            AND kept.key = gone.key AND kept.unit IS NOT DISTINCT FROM gone.unit
            AND kept.expires_on IS NOT DISTINCT FROM gone.expires_on
        """
    )
    op.execute(
        """
        DELETE FROM pantry_items AS gone USING pantry_items AS kept
        WHERE NOT kept.frozen AND gone.frozen AND kept.user_id = gone.user_id
            AND kept.key = gone.key AND kept.unit IS NOT DISTINCT FROM gone.unit
            AND kept.expires_on IS NOT DISTINCT FROM gone.expires_on
        """
    )
    op.execute("ALTER TABLE pantry_items DROP COLUMN frozen")
    op.execute(
        f"""
        ALTER TABLE pantry_items ADD CONSTRAINT {OLD}
            UNIQUE NULLS NOT DISTINCT (user_id, key, unit, expires_on)
        """
    )
