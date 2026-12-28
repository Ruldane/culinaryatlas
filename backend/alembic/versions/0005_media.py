"""Photos of the recipes."""

from alembic import op

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
        CREATE TABLE media_assets (
            id uuid CONSTRAINT pk_media_assets PRIMARY KEY DEFAULT uuidv7(),
            owner_id uuid CONSTRAINT fk_media_assets_owner_id
                REFERENCES users (id) ON DELETE SET NULL,
            folder text NOT NULL CONSTRAINT uq_media_assets_folder UNIQUE,
            status text NOT NULL DEFAULT 'processing',
            width integer,
            height integer,
            created_at timestamptz NOT NULL DEFAULT now(),
            CONSTRAINT ck_media_assets_status
                CHECK (status IN ('processing', 'ready', 'refused')),
            CONSTRAINT ck_media_assets_size
                CHECK (status <> 'ready' OR width > 0 AND height > 0)
        )
    """)
    op.execute("CREATE INDEX ix_media_assets_owner_id ON media_assets (owner_id)")
    op.execute("""
        CREATE TABLE recipe_photos (
            version_id uuid CONSTRAINT pk_recipe_photos PRIMARY KEY
                CONSTRAINT fk_recipe_photos_version_id
                REFERENCES recipe_versions (id) ON DELETE CASCADE,
            media_id uuid NOT NULL CONSTRAINT fk_recipe_photos_media_id
                REFERENCES media_assets (id),
            alt_text text NOT NULL,
            rights text NOT NULL,
            attribution text,
            license text,
            license_url text,
            source_url text,
            CONSTRAINT ck_recipe_photos_rights CHECK (rights IN ('own', 'licensed')),
            CONSTRAINT ck_recipe_photos_credits CHECK (
                rights = 'own' OR attribution IS NOT NULL
                AND license IS NOT NULL AND license_url IS NOT NULL
            )
        )
    """)
    op.execute("CREATE INDEX ix_recipe_photos_media_id ON recipe_photos (media_id)")


def downgrade() -> None:
    op.execute("DROP TABLE recipe_photos")
    op.execute("DROP TABLE media_assets")
