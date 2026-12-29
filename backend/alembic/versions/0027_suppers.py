"""A restaurant for one evening."""

from alembic import op

revision = "0027"
down_revision = "0026"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE suppers (
            id uuid CONSTRAINT pk_suppers PRIMARY KEY DEFAULT uuidv7(),
            user_id uuid NOT NULL
                CONSTRAINT fk_suppers_user_id REFERENCES users (id) ON DELETE CASCADE,
            link_hash bytea NOT NULL CONSTRAINT uq_suppers_link_hash UNIQUE,
            name text NOT NULL,
            opens_at timestamptz NOT NULL,
            seats integer NOT NULL CONSTRAINT ck_suppers_seats CHECK (seats BETWEEN 1 AND 30),
            coin text NOT NULL,
            created_at timestamptz NOT NULL DEFAULT now()
        )
        """
    )
    op.execute("CREATE INDEX ix_suppers_user_id ON suppers (user_id)")
    op.execute(
        """
        CREATE TABLE supper_dishes (
            supper_id uuid NOT NULL
                CONSTRAINT fk_supper_dishes_supper_id REFERENCES suppers (id) ON DELETE CASCADE,
            position integer NOT NULL,
            recipe_id uuid NOT NULL
                CONSTRAINT fk_supper_dishes_recipe_id REFERENCES recipes (id) ON DELETE CASCADE,
            price integer NOT NULL
                CONSTRAINT ck_supper_dishes_price CHECK (price BETWEEN 0 AND 99),
            CONSTRAINT pk_supper_dishes PRIMARY KEY (supper_id, position)
        )
        """
    )
    op.execute("CREATE INDEX ix_supper_dishes_recipe_id ON supper_dishes (recipe_id)")
    op.execute(
        """
        CREATE TABLE supper_bookings (
            id uuid CONSTRAINT pk_supper_bookings PRIMARY KEY DEFAULT uuidv7(),
            supper_id uuid NOT NULL
                CONSTRAINT fk_supper_bookings_supper_id REFERENCES suppers (id) ON DELETE CASCADE,
            name text NOT NULL,
            guests integer NOT NULL
                CONSTRAINT ck_supper_bookings_guests CHECK (guests BETWEEN 1 AND 8),
            avoids text NOT NULL DEFAULT '',
            created_at timestamptz NOT NULL DEFAULT now()
        )
        """
    )
    op.execute("CREATE INDEX ix_supper_bookings_supper_id ON supper_bookings (supper_id)")


def downgrade() -> None:
    op.execute("DROP TABLE supper_bookings")
    op.execute("DROP TABLE supper_dishes")
    op.execute("DROP TABLE suppers")
    op.execute("DELETE FROM notifications WHERE kind = 'booking'")
