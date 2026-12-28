"""The numbers of deleted accounts, to delete them again after a backup is restored."""

from alembic import op

revision = "0017"
down_revision = "0016"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
        CREATE TABLE erased_accounts (
            user_id uuid CONSTRAINT pk_erased_accounts PRIMARY KEY,
            erased_at timestamptz NOT NULL DEFAULT now()
        )
    """)
    op.execute("CREATE INDEX ix_erased_accounts_erased_at ON erased_accounts (erased_at)")


def downgrade() -> None:
    op.execute("DROP TABLE erased_accounts")
