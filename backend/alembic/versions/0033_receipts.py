"""Till receipts: a photo that tells what was bought, and the price that was really paid."""

from alembic import op

revision = "0033"
down_revision = "0032"
branch_labels = None
depends_on = None

FOUND_BY = "ALTER TABLE shop_prices ADD CONSTRAINT ck_shop_prices_found_by CHECK (found_by IN ({}))"


def upgrade() -> None:
    """Say what a photo shows, and accept a price from a receipt."""
    op.execute(
        """
        ALTER TABLE pantry_photos
            ADD COLUMN kind text NOT NULL DEFAULT 'shelf'
                CONSTRAINT ck_pantry_photos_kind CHECK (kind IN ('shelf', 'receipt')),
            ADD COLUMN receipt jsonb
        """
    )
    op.execute("ALTER TABLE shop_prices DROP CONSTRAINT ck_shop_prices_found_by")
    op.execute(FOUND_BY.format("'person', 'program', 'assistant', 'receipt'"))


def downgrade() -> None:
    """Go back. What a receipt said becomes a price written by the person."""
    op.execute("UPDATE shop_prices SET found_by = 'person' WHERE found_by = 'receipt'")
    op.execute("ALTER TABLE shop_prices DROP CONSTRAINT ck_shop_prices_found_by")
    op.execute(FOUND_BY.format("'person', 'program', 'assistant'"))
    op.execute("DELETE FROM pantry_photos WHERE kind = 'receipt'")
    op.execute("ALTER TABLE pantry_photos DROP COLUMN receipt, DROP COLUMN kind")
