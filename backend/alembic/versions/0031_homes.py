"""Homes that several people share, and their votes."""

from alembic import op

revision = "0031"
down_revision = "0030"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE homes (
            id uuid CONSTRAINT pk_homes PRIMARY KEY DEFAULT uuidv7(),
            name text NOT NULL,
            link_hash bytea CONSTRAINT uq_homes_link_hash UNIQUE,
            link_until timestamptz,
            created_at timestamptz NOT NULL DEFAULT now()
        )
        """
    )
    op.execute(
        """
        CREATE TABLE home_members (
            user_id uuid CONSTRAINT pk_home_members PRIMARY KEY
                CONSTRAINT fk_home_members_user_id REFERENCES users (id) ON DELETE CASCADE,
            home_id uuid NOT NULL
                CONSTRAINT fk_home_members_home_id REFERENCES homes (id) ON DELETE CASCADE,
            joined_at timestamptz NOT NULL DEFAULT now()
        )
        """
    )
    op.execute("CREATE INDEX ix_home_members_home_id ON home_members (home_id)")
    op.execute(
        """
        CREATE TABLE home_votes (
            id uuid CONSTRAINT pk_home_votes PRIMARY KEY DEFAULT uuidv7(),
            home_id uuid NOT NULL
                CONSTRAINT fk_home_votes_home_id REFERENCES homes (id) ON DELETE CASCADE,
            user_id uuid NOT NULL
                CONSTRAINT fk_home_votes_user_id REFERENCES users (id) ON DELETE CASCADE,
            day date NOT NULL,
            closes_at timestamptz NOT NULL,
            announced_at timestamptz,
            created_at timestamptz NOT NULL DEFAULT now()
        )
        """
    )
    op.execute("CREATE INDEX ix_home_votes_home_id ON home_votes (home_id)")
    op.execute("CREATE INDEX ix_home_votes_user_id ON home_votes (user_id)")
    op.execute(
        """
        CREATE TABLE home_vote_dishes (
            vote_id uuid
                CONSTRAINT fk_home_vote_dishes_vote_id REFERENCES home_votes (id)
                ON DELETE CASCADE,
            recipe_id uuid
                CONSTRAINT fk_home_vote_dishes_recipe_id REFERENCES recipes (id)
                ON DELETE CASCADE,
            position integer NOT NULL,
            CONSTRAINT pk_home_vote_dishes PRIMARY KEY (vote_id, recipe_id)
        )
        """
    )
    op.execute("CREATE INDEX ix_home_vote_dishes_recipe_id ON home_vote_dishes (recipe_id)")
    op.execute(
        """
        CREATE TABLE home_ballots (
            vote_id uuid,
            user_id uuid
                CONSTRAINT fk_home_ballots_user_id REFERENCES users (id) ON DELETE CASCADE,
            recipe_id uuid NOT NULL,
            CONSTRAINT pk_home_ballots PRIMARY KEY (vote_id, user_id),
            CONSTRAINT fk_home_ballots_vote_id FOREIGN KEY (vote_id, recipe_id)
                REFERENCES home_vote_dishes (vote_id, recipe_id) ON DELETE CASCADE
        )
        """
    )
    op.execute("CREATE INDEX ix_home_ballots_user_id ON home_ballots (user_id)")


def downgrade() -> None:
    op.execute("DROP TABLE home_ballots, home_vote_dishes, home_votes, home_members, homes")
    op.execute("DELETE FROM notifications WHERE kind IN ('home', 'vote', 'winner')")
