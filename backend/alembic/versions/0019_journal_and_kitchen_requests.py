"""The cooking journal, and the requests of a cook to the model outside a conversation."""

from alembic import op

revision = "0019"
down_revision = "0018"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
        CREATE TABLE cooked_meals (
            id uuid CONSTRAINT pk_cooked_meals PRIMARY KEY DEFAULT uuidv7(),
            user_id uuid NOT NULL
                CONSTRAINT fk_cooked_meals_user_id REFERENCES users (id) ON DELETE CASCADE,
            recipe_id uuid
                CONSTRAINT fk_cooked_meals_recipe_id REFERENCES recipes (id) ON DELETE SET NULL,
            title text NOT NULL,
            countries text[] NOT NULL DEFAULT '{}',
            cooked_on date NOT NULL,
            rating integer CONSTRAINT ck_cooked_meals_rating CHECK (rating BETWEEN 1 AND 5),
            note text NOT NULL DEFAULT '',
            next_time text NOT NULL DEFAULT '',
            created_at timestamptz NOT NULL DEFAULT now()
        )
    """)
    op.execute(
        "CREATE INDEX ix_cooked_meals_user_id_cooked_on ON cooked_meals (user_id, cooked_on)"
    )
    op.execute("CREATE INDEX ix_cooked_meals_recipe_id ON cooked_meals (recipe_id)")
    op.execute("""
        CREATE TABLE kitchen_requests (
            id uuid CONSTRAINT pk_kitchen_requests PRIMARY KEY DEFAULT uuidv7(),
            user_id uuid NOT NULL
                CONSTRAINT fk_kitchen_requests_user_id REFERENCES users (id) ON DELETE CASCADE,
            kind text NOT NULL CONSTRAINT ck_kitchen_requests_kind
                CHECK (kind IN ('photo', 'story', 'rescue')),
            status text NOT NULL DEFAULT 'queued' CONSTRAINT ck_kitchen_requests_status
                CHECK (status IN ('queued', 'running', 'succeeded', 'failed')),
            question jsonb NOT NULL DEFAULT '{}',
            result jsonb NOT NULL DEFAULT '{}',
            error text,
            saved_recipe_id uuid CONSTRAINT fk_kitchen_requests_saved_recipe_id
                REFERENCES recipes (id) ON DELETE SET NULL,
            created_at timestamptz NOT NULL DEFAULT now()
        )
    """)
    op.execute("CREATE INDEX ix_kitchen_requests_user_id ON kitchen_requests (user_id)")
    op.execute("CREATE INDEX ix_kitchen_requests_created_at ON kitchen_requests (created_at)")
    op.execute(
        "CREATE INDEX ix_kitchen_requests_saved_recipe_id ON kitchen_requests (saved_recipe_id)"
    )


def downgrade() -> None:
    op.execute("DROP TABLE kitchen_requests")
    op.execute("DROP TABLE cooked_meals")
