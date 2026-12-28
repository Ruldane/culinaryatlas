"""Access tokens for other programs."""

from alembic import op

revision = "0012"
down_revision = "0011"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
        CREATE TABLE api_tokens (
            id uuid DEFAULT uuidv7() CONSTRAINT pk_api_tokens PRIMARY KEY,
            user_id uuid NOT NULL CONSTRAINT fk_api_tokens_user_id
                REFERENCES users (id) ON DELETE CASCADE,
            name text NOT NULL,
            token_hash bytea NOT NULL CONSTRAINT uq_api_tokens_token_hash UNIQUE,
            scopes text[] NOT NULL,
            created_at timestamptz NOT NULL DEFAULT now(),
            expires_at timestamptz NOT NULL,
            last_used_at timestamptz
        )
    """)
    op.execute("CREATE INDEX ix_api_tokens_user_id ON api_tokens (user_id)")


def downgrade() -> None:
    op.execute("DROP TABLE api_tokens")
