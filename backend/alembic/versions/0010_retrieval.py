"""Meaning of each published recipe, as vectors."""

from alembic import op

revision = "0010"
down_revision = "0009"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # No approximate index: an exact search over a few thousand recipes takes milliseconds,
    # and it never loses a recipe when the filters are strict.
    op.execute("""
        CREATE TABLE retrieval_chunks (
            version_id uuid CONSTRAINT fk_retrieval_chunks_version_id
                REFERENCES recipe_versions (id) ON DELETE CASCADE,
            model text,
            kind text CONSTRAINT ck_retrieval_chunks_kind
                CHECK (kind IN ('overview', 'ingredients', 'method')),
            text text NOT NULL,
            embedding vector(384) NOT NULL,
            CONSTRAINT pk_retrieval_chunks PRIMARY KEY (version_id, model, kind)
        )
    """)


def downgrade() -> None:
    op.execute("DROP TABLE retrieval_chunks")
