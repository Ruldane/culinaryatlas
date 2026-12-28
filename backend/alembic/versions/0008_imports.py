"""Pages that an administrator asked to import."""

from alembic import op

revision = "0008"
down_revision = "0007"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
        CREATE TABLE import_items (
            id uuid CONSTRAINT pk_import_items PRIMARY KEY DEFAULT uuidv7(),
            page text NOT NULL CONSTRAINT uq_import_items_page UNIQUE,
            country_code text NOT NULL CONSTRAINT fk_import_items_country_code
                REFERENCES countries (code),
            status text NOT NULL DEFAULT 'waiting',
            reason text,
            content_hash text CONSTRAINT uq_import_items_content_hash UNIQUE,
            recipe_id uuid CONSTRAINT fk_import_items_recipe_id
                REFERENCES recipes (id) ON DELETE SET NULL,
            requested_by uuid CONSTRAINT fk_import_items_requested_by
                REFERENCES users (id) ON DELETE SET NULL,
            created_at timestamptz NOT NULL DEFAULT now(),
            updated_at timestamptz NOT NULL DEFAULT now(),
            CONSTRAINT ck_import_items_status CHECK (status IN ('waiting', 'staged', 'refused')),
            CONSTRAINT ck_import_items_reason CHECK ((status = 'refused') = (reason IS NOT NULL))
        )
    """)
    op.execute("CREATE INDEX ix_import_items_waiting ON import_items (id) WHERE status = 'waiting'")
    op.execute("CREATE INDEX ix_import_items_recipe_id ON import_items (recipe_id)")


def downgrade() -> None:
    op.execute("DROP TABLE import_items")
