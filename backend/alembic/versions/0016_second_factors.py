"""The second factor of an account."""

from alembic import op

revision = "0016"
down_revision = "0015"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
        CREATE TABLE second_factors (
            user_id uuid CONSTRAINT pk_second_factors PRIMARY KEY
                CONSTRAINT fk_second_factors_user_id REFERENCES users (id) ON DELETE CASCADE,
            secret bytea NOT NULL,
            confirmed boolean NOT NULL DEFAULT false,
            last_step bigint NOT NULL DEFAULT 0,
            recovery_hashes bytea[] NOT NULL DEFAULT '{}',
            created_at timestamptz NOT NULL DEFAULT now()
        )
    """)


def downgrade() -> None:
    op.execute("DROP TABLE second_factors")
