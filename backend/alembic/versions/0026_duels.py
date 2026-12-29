"""Two versions of one dish, and a vote."""

from alembic import op

revision = "0026"
down_revision = "0025"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE duels (
            id uuid CONSTRAINT pk_duels PRIMARY KEY DEFAULT uuidv7(),
            user_id uuid CONSTRAINT fk_duels_user_id REFERENCES users (id) ON DELETE SET NULL,
            left_id uuid NOT NULL
                CONSTRAINT fk_duels_left_id REFERENCES recipes (id) ON DELETE CASCADE,
            right_id uuid NOT NULL
                CONSTRAINT fk_duels_right_id REFERENCES recipes (id) ON DELETE CASCADE,
            closes_on date NOT NULL,
            created_at timestamptz NOT NULL DEFAULT now(),
            CONSTRAINT ck_duels_two_dishes CHECK (left_id <> right_id)
        )
        """
    )
    # The same two dishes meet once, whichever comes first.
    op.execute(
        "CREATE UNIQUE INDEX uq_duels_pair ON duels "
        "(least(left_id, right_id), greatest(left_id, right_id))"
    )
    op.execute("CREATE INDEX ix_duels_user_id ON duels (user_id)")
    op.execute("CREATE INDEX ix_duels_left_id ON duels (left_id)")
    op.execute("CREATE INDEX ix_duels_right_id ON duels (right_id)")
    op.execute(
        """
        CREATE TABLE duel_votes (
            duel_id uuid NOT NULL
                CONSTRAINT fk_duel_votes_duel_id REFERENCES duels (id) ON DELETE CASCADE,
            user_id uuid NOT NULL
                CONSTRAINT fk_duel_votes_user_id REFERENCES users (id) ON DELETE CASCADE,
            for_left boolean NOT NULL,
            voted_at timestamptz NOT NULL DEFAULT now(),
            CONSTRAINT pk_duel_votes PRIMARY KEY (duel_id, user_id)
        )
        """
    )
    op.execute("CREATE INDEX ix_duel_votes_user_id ON duel_votes (user_id)")


def downgrade() -> None:
    op.execute("DROP TABLE duel_votes")
    op.execute("DROP TABLE duels")
