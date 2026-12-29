"""The family book: its words, and the recipes that go in it."""

from alembic import op

revision = "0035"
down_revision = "0034"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create one book for each person who wants one."""
    op.execute(
        """
        CREATE TABLE family_books (
            user_id uuid CONSTRAINT pk_family_books PRIMARY KEY
                CONSTRAINT fk_family_books_user_id_users
                REFERENCES users (id) ON DELETE CASCADE,
            title text NOT NULL DEFAULT '',
            dedication text NOT NULL DEFAULT '',
            with_notes boolean NOT NULL DEFAULT true,
            updated_at timestamptz NOT NULL DEFAULT now()
        )
        """
    )
    op.execute(
        """
        CREATE TABLE family_book_recipes (
            user_id uuid NOT NULL
                CONSTRAINT fk_family_book_recipes_user_id_family_books
                REFERENCES family_books (user_id) ON DELETE CASCADE,
            recipe_id uuid NOT NULL
                CONSTRAINT fk_family_book_recipes_recipe_id_recipes
                REFERENCES recipes (id) ON DELETE CASCADE,
            position integer NOT NULL,
            CONSTRAINT pk_family_book_recipes PRIMARY KEY (user_id, recipe_id)
        )
        """
    )
    op.execute("CREATE INDEX ix_family_book_recipes_recipe_id ON family_book_recipes (recipe_id)")


def downgrade() -> None:
    """Drop the books. The recipes stay."""
    op.execute("DROP TABLE family_book_recipes")
    op.execute("DROP TABLE family_books")
