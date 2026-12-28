"""Favorites and private collections."""

from alembic import op

revision = "0007"
down_revision = "0006"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
        CREATE TABLE favorites (
            user_id uuid NOT NULL CONSTRAINT fk_favorites_user_id
                REFERENCES users (id) ON DELETE CASCADE,
            recipe_id uuid NOT NULL CONSTRAINT fk_favorites_recipe_id
                REFERENCES recipes (id) ON DELETE CASCADE,
            created_at timestamptz NOT NULL DEFAULT now(),
            CONSTRAINT pk_favorites PRIMARY KEY (user_id, recipe_id)
        )
    """)
    op.execute("""
        CREATE TABLE collections (
            id uuid CONSTRAINT pk_collections PRIMARY KEY DEFAULT uuidv7(),
            user_id uuid NOT NULL CONSTRAINT fk_collections_user_id
                REFERENCES users (id) ON DELETE CASCADE,
            name text NOT NULL,
            created_at timestamptz NOT NULL DEFAULT now()
        )
    """)
    op.execute("CREATE UNIQUE INDEX uq_collections_name ON collections (user_id, lower(name))")
    op.execute("""
        CREATE TABLE collection_items (
            collection_id uuid NOT NULL CONSTRAINT fk_collection_items_collection_id
                REFERENCES collections (id) ON DELETE CASCADE,
            recipe_id uuid NOT NULL CONSTRAINT fk_collection_items_recipe_id
                REFERENCES recipes (id) ON DELETE CASCADE,
            created_at timestamptz NOT NULL DEFAULT now(),
            CONSTRAINT pk_collection_items PRIMARY KEY (collection_id, recipe_id)
        )
    """)
    for table in ("favorites", "collection_items"):
        op.execute(f"CREATE INDEX ix_{table}_recipe_id ON {table} (recipe_id)")


def downgrade() -> None:
    for table in ("collection_items", "collections", "favorites"):
        op.execute(f"DROP TABLE {table}")
