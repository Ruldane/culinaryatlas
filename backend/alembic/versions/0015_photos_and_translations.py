"""Photos of the pantry being read, and translations of the recipes."""

from alembic import op

revision = "0015"
down_revision = "0014"
branch_labels = None
depends_on = None


def _status(table: str) -> str:
    return (
        f"status text NOT NULL DEFAULT 'queued' CONSTRAINT ck_{table}_status "
        "CHECK (status IN ('queued', 'running', 'succeeded', 'failed'))"
    )


def upgrade() -> None:
    op.execute(f"""
        CREATE TABLE pantry_photos (
            id uuid DEFAULT uuidv7() CONSTRAINT pk_pantry_photos PRIMARY KEY,
            user_id uuid NOT NULL CONSTRAINT fk_pantry_photos_user_id
                REFERENCES users (id) ON DELETE CASCADE,
            {_status("pantry_photos")},
            foods jsonb NOT NULL DEFAULT '[]',
            error text,
            created_at timestamptz NOT NULL DEFAULT now()
        )
    """)
    op.execute("CREATE INDEX ix_pantry_photos_user_id ON pantry_photos (user_id)")
    op.execute("CREATE INDEX ix_pantry_photos_created_at ON pantry_photos (created_at)")
    op.execute(f"""
        CREATE TABLE recipe_translations (
            version_id uuid NOT NULL CONSTRAINT fk_recipe_translations_version_id
                REFERENCES recipe_versions (id) ON DELETE CASCADE,
            language text NOT NULL CONSTRAINT ck_recipe_translations_language
                CHECK (language IN ('en', 'fr')),
            {_status("recipe_translations")},
            content jsonb,
            error text,
            created_at timestamptz NOT NULL DEFAULT now(),
            CONSTRAINT pk_recipe_translations PRIMARY KEY (version_id, language)
        )
    """)


def downgrade() -> None:
    op.execute("DROP TABLE recipe_translations, pantry_photos")
