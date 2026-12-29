"""Recipes without their name."""

from alembic import op

revision = "0028"
down_revision = "0027"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE ghosts (
            id uuid CONSTRAINT pk_ghosts PRIMARY KEY DEFAULT uuidv7(),
            user_id uuid NOT NULL
                CONSTRAINT fk_ghosts_user_id REFERENCES users (id) ON DELETE CASCADE,
            recipe_id uuid NOT NULL
                CONSTRAINT fk_ghosts_recipe_id REFERENCES recipes (id) ON DELETE CASCADE,
            clues jsonb NOT NULL,
            revealed integer NOT NULL DEFAULT 1,
            guesses integer NOT NULL DEFAULT 0,
            status text NOT NULL DEFAULT 'open'
                CONSTRAINT ck_ghosts_status CHECK (status IN ('open', 'found', 'escaped')),
            created_at timestamptz NOT NULL DEFAULT now()
        )
        """
    )
    op.execute("CREATE INDEX ix_ghosts_recipe_id ON ghosts (recipe_id)")
    op.execute("CREATE INDEX ix_ghosts_user_id ON ghosts (user_id)")
    op.execute("CREATE UNIQUE INDEX uq_ghosts_open ON ghosts (user_id) WHERE status = 'open'")


def downgrade() -> None:
    op.execute("DROP TABLE ghosts")
