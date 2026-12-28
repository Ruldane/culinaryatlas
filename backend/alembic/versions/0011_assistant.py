"""Conversations with the assistant, what they cost, and recipes made from another one."""

from alembic import op

revision = "0011"
down_revision = "0010"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
        ALTER TABLE recipe_versions ADD COLUMN parent_version_id uuid
            CONSTRAINT fk_recipe_versions_parent_version_id
            REFERENCES recipe_versions (id) ON DELETE SET NULL
    """)
    op.execute("""
        ALTER TABLE recipe_drafts ADD COLUMN parent_version_id uuid
            CONSTRAINT fk_recipe_drafts_parent_version_id
            REFERENCES recipe_versions (id) ON DELETE SET NULL
    """)
    op.execute("""
        CREATE INDEX ix_recipe_versions_parent_version_id ON recipe_versions (parent_version_id)
    """)
    op.execute("""
        CREATE INDEX ix_recipe_drafts_parent_version_id ON recipe_drafts (parent_version_id)
    """)
    op.execute("""
        CREATE TABLE assistant_threads (
            id uuid DEFAULT uuidv7() CONSTRAINT pk_assistant_threads PRIMARY KEY,
            user_id uuid NOT NULL CONSTRAINT fk_assistant_threads_user_id
                REFERENCES users (id) ON DELETE CASCADE,
            title text NOT NULL,
            created_at timestamptz NOT NULL DEFAULT now(),
            updated_at timestamptz NOT NULL DEFAULT now()
        )
    """)
    op.execute("CREATE INDEX ix_assistant_threads_user_id ON assistant_threads (user_id)")
    op.execute("""
        CREATE TABLE ai_runs (
            id uuid DEFAULT uuidv7() CONSTRAINT pk_ai_runs PRIMARY KEY,
            thread_id uuid NOT NULL CONSTRAINT fk_ai_runs_thread_id
                REFERENCES assistant_threads (id) ON DELETE CASCADE,
            user_id uuid NOT NULL CONSTRAINT fk_ai_runs_user_id
                REFERENCES users (id) ON DELETE CASCADE,
            request_key uuid NOT NULL,
            kind text NOT NULL CONSTRAINT ck_ai_runs_kind CHECK (kind IN ('ask', 'adapt')),
            question text NOT NULL,
            options jsonb NOT NULL,
            parent_version_id uuid CONSTRAINT fk_ai_runs_parent_version_id
                REFERENCES recipe_versions (id) ON DELETE SET NULL,
            may_write boolean NOT NULL,
            status text NOT NULL DEFAULT 'queued' CONSTRAINT ck_ai_runs_status
                CHECK (status IN ('queued', 'running', 'succeeded', 'failed', 'canceled')),
            stage text,
            result jsonb,
            error text,
            saved_recipe_id uuid CONSTRAINT fk_ai_runs_saved_recipe_id
                REFERENCES recipes (id) ON DELETE SET NULL,
            created_at timestamptz NOT NULL DEFAULT now(),
            finished_at timestamptz,
            CONSTRAINT uq_ai_runs_user_id_request_key UNIQUE (user_id, request_key)
        )
    """)
    for column in ("thread_id", "parent_version_id", "saved_recipe_id"):
        op.execute(f"CREATE INDEX ix_ai_runs_{column} ON ai_runs ({column})")
    # Kept without any text when the conversation is deleted: the budget needs the past.
    op.execute("""
        CREATE TABLE ai_calls (
            id uuid DEFAULT uuidv7() CONSTRAINT pk_ai_calls PRIMARY KEY,
            run_id uuid CONSTRAINT fk_ai_calls_run_id
                REFERENCES ai_runs (id) ON DELETE SET NULL,
            task text NOT NULL,
            model text NOT NULL,
            prompt_version text NOT NULL,
            outcome text NOT NULL,
            input_tokens integer NOT NULL,
            output_tokens integer NOT NULL,
            cost_micros bigint NOT NULL,
            latency_ms integer NOT NULL,
            created_at timestamptz NOT NULL DEFAULT now()
        )
    """)
    op.execute("CREATE INDEX ix_ai_calls_run_id ON ai_calls (run_id)")
    op.execute("CREATE INDEX ix_ai_calls_created_at ON ai_calls (created_at)")


def downgrade() -> None:
    for table in ("ai_calls", "ai_runs", "assistant_threads"):
        op.execute(f"DROP TABLE {table}")
    op.execute("ALTER TABLE recipe_drafts DROP COLUMN parent_version_id")
    op.execute("ALTER TABLE recipe_versions DROP COLUMN parent_version_id")
