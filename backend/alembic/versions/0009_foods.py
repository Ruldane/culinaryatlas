"""Foods of each recipe, and what a household leaves out."""

from alembic import op

revision = "0009"
down_revision = "0008"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Filled by "python -m app.manage reindex", which runs after the migrations.
    op.execute("""
        ALTER TABLE recipe_search
            ADD foods text[] NOT NULL DEFAULT '{}',
            ADD words text[] NOT NULL DEFAULT '{}',
            ADD groups text[] NOT NULL DEFAULT '{}'
    """)
    op.execute("CREATE INDEX ix_recipe_search_foods ON recipe_search USING gin (foods)")
    op.execute("""
        CREATE TABLE user_preferences (
            user_id uuid CONSTRAINT pk_user_preferences PRIMARY KEY
                CONSTRAINT fk_user_preferences_user_id REFERENCES users (id) ON DELETE CASCADE,
            household_size integer CONSTRAINT ck_user_preferences_household_size
                CHECK (household_size BETWEEN 1 AND 20),
            excluded_groups text[] NOT NULL DEFAULT '{}',
            excluded_foods text[] NOT NULL DEFAULT '{}',
            appliances text[] NOT NULL DEFAULT '{}',
            updated_at timestamptz NOT NULL DEFAULT now()
        )
    """)


def downgrade() -> None:
    op.execute("DROP TABLE user_preferences")
    op.execute("DROP INDEX ix_recipe_search_foods")
    op.execute("ALTER TABLE recipe_search DROP foods, DROP words, DROP groups")
