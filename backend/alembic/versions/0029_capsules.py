"""Words and a voice that open on a later day."""

from alembic import op

revision = "0029"
down_revision = "0028"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE capsules (
            id uuid CONSTRAINT pk_capsules PRIMARY KEY DEFAULT uuidv7(),
            user_id uuid NOT NULL
                CONSTRAINT fk_capsules_user_id REFERENCES users (id) ON DELETE CASCADE,
            recipe_id uuid
                CONSTRAINT fk_capsules_recipe_id REFERENCES recipes (id) ON DELETE SET NULL,
            link_hash bytea NOT NULL CONSTRAINT uq_capsules_link_hash UNIQUE,
            recipient text NOT NULL,
            words text NOT NULL,
            voice_key text,
            voice_type text,
            opens_on date NOT NULL,
            announced_at timestamptz,
            created_at timestamptz NOT NULL DEFAULT now()
        )
        """
    )
    op.execute("CREATE INDEX ix_capsules_user_id ON capsules (user_id)")
    op.execute("CREATE INDEX ix_capsules_recipe_id ON capsules (recipe_id)")


def downgrade() -> None:
    op.execute("DROP TABLE capsules")
    op.execute("DELETE FROM notifications WHERE kind = 'capsule'")
