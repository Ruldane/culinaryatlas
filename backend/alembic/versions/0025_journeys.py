"""Around the world in 80 dinners."""

from alembic import op

revision = "0025"
down_revision = "0024"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE journeys (
            id uuid CONSTRAINT pk_journeys PRIMARY KEY DEFAULT uuidv7(),
            user_id uuid NOT NULL CONSTRAINT uq_journeys_user_id UNIQUE
                CONSTRAINT fk_journeys_user_id REFERENCES users (id) ON DELETE CASCADE,
            started_on date NOT NULL,
            stops text[] NOT NULL,
            created_at timestamptz NOT NULL DEFAULT now()
        )
        """
    )


def downgrade() -> None:
    op.execute("DROP TABLE journeys")
