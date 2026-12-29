"""Fill an empty database with many invented recipes, made from the samples."""

from sqlalchemy import Engine, text

# Endings that make the titles differ, so that some words are common and others rare.
MAKES = (
    "winter summer quick slow smoked golden crisp spicy sweet sour roasted grilled braised "
    "steamed pickled buttered creamy light rustic festive monday village harbor mountain river"
)

COPY = """
CREATE TEMP TABLE model AS
  SELECT row_number() OVER (ORDER BY r.slug) - 1 AS place, r.published_version_id AS version_id,
         r.id AS recipe_id
  FROM recipes r WHERE r.published_version_id IS NOT NULL;
CREATE TEMP TABLE made AS
  SELECT n, uuidv7() AS recipe_id, uuidv7() AS version_id, m.version_id AS from_version,
         m.recipe_id AS from_recipe,
         (CAST(:makes AS text[]))[1 + n % 25] || ' ' || (CAST(:makes AS text[]))[1 + (n / 25) % 25]
           || ' n' || n AS words
  FROM generate_series(1, :count) n JOIN model m ON m.place = n % (SELECT count(*) FROM model);
INSERT INTO recipes (id, slug, published_at)
  SELECT recipe_id, 'made-' || n, now() - n * interval '1 minute' FROM made;
INSERT INTO recipe_versions (id, recipe_id, revision, origin, language, title, description,
    servings, prep_minutes, cook_minutes, total_minutes, difficulty)
  SELECT m.version_id, m.recipe_id, 1, v.origin, v.language, v.title || ' ' || m.words,
    v.description, v.servings, v.prep_minutes, v.cook_minutes, 5 + m.n % 240, v.difficulty
  FROM made m JOIN recipe_versions v ON v.id = m.from_version;
UPDATE recipes r SET published_version_id = m.version_id FROM made m WHERE m.recipe_id = r.id;
INSERT INTO recipe_ingredients
    (version_id, position, ingredient_id, section, quantity, quantity_max, unit, name, note, text)
  SELECT m.version_id, i.position, i.ingredient_id, i.section, i.quantity, i.quantity_max,
    i.unit, i.name, i.note, i.text
  FROM made m JOIN recipe_ingredients i ON i.version_id = m.from_version;
INSERT INTO recipe_steps (version_id, position, instruction, duration_seconds)
  SELECT m.version_id, s.position, s.instruction, s.duration_seconds
  FROM made m JOIN recipe_steps s ON s.version_id = m.from_version;
INSERT INTO recipe_countries (version_id, country_code, position)
  SELECT m.version_id, c.code, 0 FROM made m
  JOIN (SELECT code, row_number() OVER (ORDER BY code) - 1 AS place FROM countries) c
    ON c.place = m.n % (SELECT count(*) FROM countries);
INSERT INTO recipe_terms (version_id, term_id)
  SELECT m.version_id, t.term_id FROM made m JOIN recipe_terms t ON t.version_id = m.from_version;
INSERT INTO recipe_search (recipe_id, document, names, foods, words, groups)
  SELECT m.recipe_id, s.document || to_tsvector('culinary', m.words), s.names || ' ' || m.words,
    s.foods, s.words, s.groups
  FROM made m JOIN recipe_search s ON s.recipe_id = m.from_recipe;
INSERT INTO retrieval_chunks (version_id, model, kind, text, embedding)
  SELECT m.version_id, 'load', kind, 'invented',
    ARRAY(SELECT random() - 0.5 + 0 * m.n FROM generate_series(1, 384))::vector
  FROM made m CROSS JOIN unnest(ARRAY['overview', 'ingredients', 'method']) kind;
"""


def fill(engine: Engine, count: int) -> None:
    """Add recipes with their lines, their words and vectors without meaning."""
    with engine.begin() as connection:
        for statement in COPY.split(";\n"):
            if statement.strip():
                values = {"makes": MAKES.split(), "count": count}
                used = {name: value for name, value in values.items() if f":{name}" in statement}
                connection.execute(text(statement), used)
    with engine.connect().execution_options(isolation_level="AUTOCOMMIT") as connection:
        connection.execute(text("VACUUM ANALYZE"))
