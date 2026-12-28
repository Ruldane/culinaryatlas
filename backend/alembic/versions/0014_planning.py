"""Pantry, meal plan, shopping lists and the consent to personal suggestions."""

from alembic import op

revision = "0014"
down_revision = "0013"
branch_labels = None
depends_on = None


def _user(table: str) -> str:
    return (
        f"user_id uuid NOT NULL CONSTRAINT fk_{table}_user_id "
        "REFERENCES users (id) ON DELETE CASCADE"
    )


def _measured(table: str) -> str:
    return (
        f"quantity numeric CONSTRAINT ck_{table}_quantity CHECK (quantity > 0), unit text, "
        f"CONSTRAINT ck_{table}_unit CHECK (unit IS NULL OR quantity IS NOT NULL)"
    )


def upgrade() -> None:
    op.execute("""
        ALTER TABLE user_preferences
        ADD COLUMN personal_suggestions boolean NOT NULL DEFAULT false
    """)
    op.execute(f"""
        CREATE TABLE pantry_items (
            id uuid DEFAULT uuidv7() CONSTRAINT pk_pantry_items PRIMARY KEY,
            {_user("pantry_items")},
            name text NOT NULL,
            key text NOT NULL,
            {_measured("pantry_items")},
            expires_on date,
            CONSTRAINT uq_pantry_items_user_id_key_unit_expires_on
                UNIQUE NULLS NOT DISTINCT (user_id, key, unit, expires_on)
        )
    """)
    op.execute(f"""
        CREATE TABLE meal_plan_entries (
            id uuid DEFAULT uuidv7() CONSTRAINT pk_meal_plan_entries PRIMARY KEY,
            {_user("meal_plan_entries")},
            recipe_id uuid NOT NULL CONSTRAINT fk_meal_plan_entries_recipe_id
                REFERENCES recipes (id) ON DELETE CASCADE,
            day date NOT NULL,
            slot text NOT NULL CONSTRAINT ck_meal_plan_entries_slot
                CHECK (slot IN ('breakfast', 'lunch', 'dinner', 'snack')),
            servings integer CONSTRAINT ck_meal_plan_entries_servings
                CHECK (servings BETWEEN 1 AND 100)
        )
    """)
    op.execute("CREATE INDEX ix_meal_plan_entries_user_id_day ON meal_plan_entries (user_id, day)")
    op.execute("CREATE INDEX ix_meal_plan_entries_recipe_id ON meal_plan_entries (recipe_id)")
    op.execute(f"""
        CREATE TABLE shopping_lists (
            id uuid DEFAULT uuidv7() CONSTRAINT pk_shopping_lists PRIMARY KEY,
            {_user("shopping_lists")},
            name text NOT NULL,
            created_at timestamptz NOT NULL DEFAULT now()
        )
    """)
    op.execute("CREATE INDEX ix_shopping_lists_user_id ON shopping_lists (user_id)")
    op.execute(f"""
        CREATE TABLE shopping_items (
            id uuid DEFAULT uuidv7() CONSTRAINT pk_shopping_items PRIMARY KEY,
            list_id uuid NOT NULL CONSTRAINT fk_shopping_items_list_id
                REFERENCES shopping_lists (id) ON DELETE CASCADE,
            name text NOT NULL,
            {_measured("shopping_items")},
            sources text[] NOT NULL DEFAULT '{{}}',
            at_home text CONSTRAINT ck_shopping_items_at_home
                CHECK (at_home IN ('pantry', 'staple')),
            bought boolean NOT NULL DEFAULT false
        )
    """)
    op.execute("CREATE INDEX ix_shopping_items_list_id ON shopping_items (list_id)")


def downgrade() -> None:
    op.execute("DROP TABLE shopping_items, shopping_lists, meal_plan_entries, pantry_items")
    op.execute("ALTER TABLE user_preferences DROP COLUMN personal_suggestions")
