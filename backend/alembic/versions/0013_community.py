"""Follows, blocks, comments, messages, notifications and moderation."""

from alembic import op

revision = "0013"
down_revision = "0012"
branch_labels = None
depends_on = None


def _user(table: str, column: str, on_delete: str = "CASCADE") -> str:
    return (
        f"{column} uuid {'NOT NULL ' if on_delete == 'CASCADE' else ''}"
        f"CONSTRAINT fk_{table}_{column} REFERENCES users (id) ON DELETE {on_delete}"
    )


def _recipe(table: str, extra: str = "NOT NULL") -> str:
    return (
        f"recipe_id uuid {extra} CONSTRAINT fk_{table}_recipe_id "
        "REFERENCES recipes (id) ON DELETE CASCADE"
    )


def _people() -> None:
    for table, one, other in (
        ("follows", "follower_id", "followed_id"),
        ("blocks", "blocker_id", "blocked_id"),
    ):
        op.execute(f"""
            CREATE TABLE {table} (
                {_user(table, one)},
                {_user(table, other)},
                created_at timestamptz NOT NULL DEFAULT now(),
                CONSTRAINT pk_{table} PRIMARY KEY ({one}, {other}),
                CONSTRAINT ck_{table}_not_self CHECK ({one} <> {other})
            )
        """)
        op.execute(f"CREATE INDEX ix_{table}_{other} ON {table} ({other})")
    op.execute(f"""
        CREATE TABLE community_settings (
            {_user("community_settings", "user_id")}
                CONSTRAINT pk_community_settings PRIMARY KEY,
            messages_from text NOT NULL DEFAULT 'nobody'
                CONSTRAINT ck_community_settings_messages_from
                CHECK (messages_from IN ('nobody', 'followers'))
        )
    """)


def _comments() -> None:
    op.execute(f"""
        CREATE TABLE comments (
            id uuid DEFAULT uuidv7() CONSTRAINT pk_comments PRIMARY KEY,
            {_recipe("comments")},
            {_user("comments", "author_id")},
            body text NOT NULL,
            created_at timestamptz NOT NULL DEFAULT now(),
            edited_at timestamptz,
            hidden_at timestamptz
        )
    """)
    op.execute("CREATE INDEX ix_comments_recipe_id ON comments (recipe_id)")
    op.execute("CREATE INDEX ix_comments_author_id ON comments (author_id)")
    op.execute(f"""
        CREATE TABLE reactions (
            {_recipe("reactions")},
            {_user("reactions", "user_id")},
            kind text NOT NULL CONSTRAINT ck_reactions_kind CHECK (kind IN ('loved', 'cooked')),
            CONSTRAINT pk_reactions PRIMARY KEY (recipe_id, user_id, kind)
        )
    """)
    op.execute("CREATE INDEX ix_reactions_user_id ON reactions (user_id)")


def _notifications() -> None:
    op.execute(f"""
        CREATE TABLE notifications (
            id uuid DEFAULT uuidv7() CONSTRAINT pk_notifications PRIMARY KEY,
            {_user("notifications", "user_id")},
            kind text NOT NULL,
            actor_id uuid CONSTRAINT fk_notifications_actor_id
                REFERENCES users (id) ON DELETE CASCADE,
            {_recipe("notifications", "")},
            created_at timestamptz NOT NULL DEFAULT now(),
            read_at timestamptz
        )
    """)
    op.execute("CREATE INDEX ix_notifications_latest ON notifications (user_id, created_at DESC)")
    op.execute("CREATE INDEX ix_notifications_actor_id ON notifications (actor_id)")
    op.execute("CREATE INDEX ix_notifications_recipe_id ON notifications (recipe_id)")
    op.execute("""
        CREATE UNIQUE INDEX uq_notifications_unread
        ON notifications (user_id, kind, actor_id, recipe_id) NULLS NOT DISTINCT
        WHERE read_at IS NULL
    """)
    op.execute(f"""
        CREATE TABLE muted_notifications (
            {_user("muted_notifications", "user_id")}
                CONSTRAINT pk_muted_notifications PRIMARY KEY,
            kinds text[] NOT NULL
        )
    """)


def _messages() -> None:
    op.execute(f"""
        CREATE TABLE conversations (
            id uuid DEFAULT uuidv7() CONSTRAINT pk_conversations PRIMARY KEY,
            {_user("conversations", "first_id")},
            {_user("conversations", "second_id")},
            updated_at timestamptz NOT NULL DEFAULT now(),
            CONSTRAINT uq_conversations_first_id_second_id UNIQUE (first_id, second_id),
            CONSTRAINT ck_conversations_order CHECK (first_id < second_id)
        )
    """)
    op.execute("CREATE INDEX ix_conversations_second_id ON conversations (second_id)")
    op.execute(f"""
        CREATE TABLE conversation_reads (
            conversation_id uuid NOT NULL CONSTRAINT fk_conversation_reads_conversation_id
                REFERENCES conversations (id) ON DELETE CASCADE,
            {_user("conversation_reads", "user_id")},
            read_at timestamptz NOT NULL DEFAULT now(),
            CONSTRAINT pk_conversation_reads PRIMARY KEY (conversation_id, user_id)
        )
    """)
    op.execute("CREATE INDEX ix_conversation_reads_user_id ON conversation_reads (user_id)")
    op.execute(f"""
        CREATE TABLE messages (
            id uuid DEFAULT uuidv7() CONSTRAINT pk_messages PRIMARY KEY,
            conversation_id uuid NOT NULL CONSTRAINT fk_messages_conversation_id
                REFERENCES conversations (id) ON DELETE CASCADE,
            {_user("messages", "sender_id")},
            request_key uuid NOT NULL,
            body text NOT NULL,
            created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
            hidden_at timestamptz,
            CONSTRAINT uq_messages_sender_id_request_key UNIQUE (sender_id, request_key)
        )
    """)
    op.execute("CREATE INDEX ix_messages_latest ON messages (conversation_id, created_at DESC)")


def _moderation() -> None:
    targets = "CHECK (target IN ('recipe', 'comment', 'message', 'person'))"
    op.execute(f"""
        CREATE TABLE reports (
            id uuid DEFAULT uuidv7() CONSTRAINT pk_reports PRIMARY KEY,
            {_user("reports", "reporter_id", "SET NULL")},
            target text NOT NULL CONSTRAINT ck_reports_target {targets},
            target_id uuid NOT NULL,
            {_user("reports", "person_id", "SET NULL")},
            excerpt text NOT NULL,
            reason text NOT NULL CONSTRAINT ck_reports_reason
                CHECK (reason IN ('unsafe', 'harassment', 'spam', 'rights', 'other')),
            note text NOT NULL,
            created_at timestamptz NOT NULL DEFAULT now(),
            closed_at timestamptz
        )
    """)
    op.execute("CREATE INDEX ix_reports_person_id ON reports (person_id)")
    op.execute("""
        CREATE UNIQUE INDEX uq_reports_open ON reports (reporter_id, target, target_id)
        WHERE closed_at IS NULL
    """)
    op.execute(f"""
        CREATE TABLE moderation_actions (
            id uuid DEFAULT uuidv7() CONSTRAINT pk_moderation_actions PRIMARY KEY,
            {_user("moderation_actions", "moderator_id", "SET NULL")},
            action text NOT NULL CONSTRAINT ck_moderation_actions_action CHECK (
                action IN ('dismissed', 'hidden', 'suspended', 'undone', 'upheld')
            ),
            target text NOT NULL CONSTRAINT ck_moderation_actions_target {targets},
            target_id uuid NOT NULL,
            {_user("moderation_actions", "person_id", "SET NULL")},
            excerpt text NOT NULL,
            note text NOT NULL,
            created_at timestamptz NOT NULL DEFAULT clock_timestamp()
        )
    """)
    for column in ("moderator_id", "person_id"):
        op.execute(f"CREATE INDEX ix_moderation_actions_{column} ON moderation_actions ({column})")
    op.execute("""
        CREATE INDEX ix_moderation_actions_target
        ON moderation_actions (target, target_id, created_at DESC)
    """)
    op.execute("""
        CREATE TABLE appeals (
            action_id uuid NOT NULL CONSTRAINT pk_appeals PRIMARY KEY
                CONSTRAINT fk_appeals_action_id
                REFERENCES moderation_actions (id) ON DELETE CASCADE,
            body text NOT NULL,
            created_at timestamptz NOT NULL DEFAULT now(),
            closed_at timestamptz
        )
    """)


def upgrade() -> None:
    _people()
    _comments()
    _notifications()
    _messages()
    _moderation()


def downgrade() -> None:
    op.execute("""
        DROP TABLE appeals, moderation_actions, reports, messages, conversation_reads,
            conversations, muted_notifications, notifications, reactions, comments,
            community_settings, blocks, follows
    """)
