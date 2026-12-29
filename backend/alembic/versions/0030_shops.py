"""Shops, and the prices that were seen there."""

from alembic import op

revision = "0030"
down_revision = "0029"
branch_labels = None
depends_on = None

KINDS = "('photo', 'story', 'rescue', 'memory'{})"


def _allow_kinds(more: str) -> None:
    op.execute("ALTER TABLE kitchen_requests DROP CONSTRAINT ck_kitchen_requests_kind")
    op.execute(
        "ALTER TABLE kitchen_requests ADD CONSTRAINT ck_kitchen_requests_kind "
        f"CHECK (kind IN {KINDS.format(more)})"
    )


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE shops (
            id uuid CONSTRAINT pk_shops PRIMARY KEY DEFAULT uuidv7(),
            user_id uuid NOT NULL
                CONSTRAINT fk_shops_user_id REFERENCES users (id) ON DELETE CASCADE,
            name text NOT NULL,
            place text NOT NULL DEFAULT '',
            country text NOT NULL
                CONSTRAINT fk_shops_country REFERENCES countries (code) ON DELETE RESTRICT,
            currency text NOT NULL CONSTRAINT ck_shops_currency CHECK (currency ~ '^[A-Z]{3}$'),
            created_at timestamptz NOT NULL DEFAULT now()
        )
        """
    )
    op.execute("CREATE INDEX ix_shops_user_id ON shops (user_id)")
    op.execute("CREATE INDEX ix_shops_country ON shops (country)")
    op.execute(
        """
        CREATE TABLE shop_prices (
            id uuid CONSTRAINT pk_shop_prices PRIMARY KEY DEFAULT uuidv7(),
            shop_id uuid NOT NULL
                CONSTRAINT fk_shop_prices_shop_id REFERENCES shops (id) ON DELETE CASCADE,
            key text NOT NULL,
            food text NOT NULL,
            product text NOT NULL DEFAULT '',
            price numeric(12, 2) NOT NULL CONSTRAINT ck_shop_prices_price CHECK (price > 0),
            quantity numeric NOT NULL CONSTRAINT ck_shop_prices_quantity CHECK (quantity > 0),
            unit text,
            loose boolean NOT NULL DEFAULT false,
            basis text NOT NULL
                CONSTRAINT ck_shop_prices_basis CHECK (basis IN ('shop', 'other')),
            source text,
            found_by text NOT NULL CONSTRAINT ck_shop_prices_found_by
                CHECK (found_by IN ('person', 'program', 'assistant')),
            found_on timestamptz NOT NULL DEFAULT now(),
            CONSTRAINT uq_shop_prices_shop_id_key UNIQUE (shop_id, key)
        )
        """
    )
    _allow_kinds(", 'prices'")


def downgrade() -> None:
    op.execute("DELETE FROM kitchen_requests WHERE kind = 'prices'")
    _allow_kinds("")
    op.execute("DROP TABLE shop_prices")
    op.execute("DROP TABLE shops")
