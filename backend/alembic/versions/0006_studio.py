"""Drafts of recipes and the decisions about them."""

from alembic import op

revision = "0006"
down_revision = "0005"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
        CREATE TABLE recipe_drafts (
            recipe_id uuid CONSTRAINT pk_recipe_drafts PRIMARY KEY
                CONSTRAINT fk_recipe_drafts_recipe_id REFERENCES recipes (id) ON DELETE CASCADE,
            content jsonb NOT NULL,
            revision integer NOT NULL DEFAULT 1,
            origin text NOT NULL,
            source jsonb,
            status text NOT NULL DEFAULT 'editing',
            submitted_version_id uuid CONSTRAINT fk_recipe_drafts_submitted_version_id
                REFERENCES recipe_versions (id),
            note text,
            media_id uuid CONSTRAINT fk_recipe_drafts_media_id REFERENCES media_assets (id),
            updated_at timestamptz NOT NULL DEFAULT now(),
            CONSTRAINT ck_recipe_drafts_status
                CHECK (status IN ('editing', 'submitted', 'returned', 'published')),
            CONSTRAINT ck_recipe_drafts_origin CHECK (origin IN ('user', 'imported', 'ai')),
            CONSTRAINT ck_recipe_drafts_submitted
                CHECK ((status = 'submitted') = (submitted_version_id IS NOT NULL))
        )
    """)
    for column in ("status", "submitted_version_id", "media_id"):
        op.execute(f"CREATE INDEX ix_recipe_drafts_{column} ON recipe_drafts ({column})")
    op.execute("""
        CREATE TABLE recipe_reviews (
            id uuid CONSTRAINT pk_recipe_reviews PRIMARY KEY DEFAULT uuidv7(),
            recipe_id uuid CONSTRAINT fk_recipe_reviews_recipe_id
                REFERENCES recipes (id) ON DELETE SET NULL,
            title text NOT NULL,
            reviewer_id uuid CONSTRAINT fk_recipe_reviews_reviewer_id
                REFERENCES users (id) ON DELETE SET NULL,
            decision text NOT NULL,
            note text,
            created_at timestamptz NOT NULL DEFAULT now(),
            CONSTRAINT ck_recipe_reviews_decision
                CHECK (decision IN ('approved', 'returned', 'retracted', 'restored'))
        )
    """)
    for column in ("recipe_id", "reviewer_id"):
        op.execute(f"CREATE INDEX ix_recipe_reviews_{column} ON recipe_reviews ({column})")


def downgrade() -> None:
    op.execute("DROP TABLE recipe_reviews")
    op.execute("DROP TABLE recipe_drafts")
