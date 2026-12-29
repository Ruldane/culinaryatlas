"""Dishes sent as postcards."""

from alembic import op

revision = "0023"
down_revision = "0022"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE postcards (
            id uuid CONSTRAINT pk_postcards PRIMARY KEY DEFAULT uuidv7(),
            user_id uuid NOT NULL
                CONSTRAINT fk_postcards_user_id REFERENCES users (id) ON DELETE CASCADE,
            recipe_id uuid NOT NULL
                CONSTRAINT fk_postcards_recipe_id REFERENCES recipes (id) ON DELETE CASCADE,
            link_hash bytea NOT NULL CONSTRAINT uq_postcards_link_hash UNIQUE,
            recipient text NOT NULL,
            words text NOT NULL,
            signature text NOT NULL,
            created_at timestamptz NOT NULL DEFAULT now(),
            opened_at timestamptz
        )
        """
    )
    op.execute("CREATE INDEX ix_postcards_user_id ON postcards (user_id)")
    op.execute("CREATE INDEX ix_postcards_recipe_id ON postcards (recipe_id)")


def downgrade() -> None:
    op.execute("DROP TABLE postcards")
    op.execute("DELETE FROM notifications WHERE kind = 'postcard'")
