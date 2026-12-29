"""Dinners that two distant kitchens cook together."""

from alembic import op

revision = "0022"
down_revision = "0021"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE dinners (
            id uuid CONSTRAINT pk_dinners PRIMARY KEY DEFAULT uuidv7(),
            user_id uuid NOT NULL
                CONSTRAINT fk_dinners_user_id REFERENCES users (id) ON DELETE CASCADE,
            recipe_id uuid NOT NULL
                CONSTRAINT fk_dinners_recipe_id REFERENCES recipes (id) ON DELETE CASCADE,
            link_hash bytea NOT NULL CONSTRAINT uq_dinners_link_hash UNIQUE,
            serve_at timestamptz NOT NULL,
            host_steps integer NOT NULL DEFAULT 0,
            host_seated boolean NOT NULL DEFAULT false,
            guest_name text,
            guest_joined boolean NOT NULL DEFAULT false,
            guest_steps integer NOT NULL DEFAULT 0,
            guest_seated boolean NOT NULL DEFAULT false,
            created_at timestamptz NOT NULL DEFAULT now()
        )
        """
    )
    op.execute("CREATE INDEX ix_dinners_user_id ON dinners (user_id)")
    op.execute("CREATE INDEX ix_dinners_recipe_id ON dinners (recipe_id)")


def downgrade() -> None:
    op.execute("DROP TABLE dinners")
    op.execute("DELETE FROM notifications WHERE kind = 'dinner'")
