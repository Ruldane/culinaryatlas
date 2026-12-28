# Data model and persistence

Use UUID primary keys for domain objects, UTC timestamps, foreign keys, transactional migrations and explicit uniqueness/ownership constraints. The schema below is conceptual; confirm cardinalities and migration strategy before coding.

## Accounts and community

| Table | Important fields / constraints |
|---|---|
| users | id, normalized unique email, password_hash, status, role, email_verified_at, created_at |
| profiles | user_id unique, handle unique, display_name, biography; later avatar_media_id |
| sessions | token_hash, user_id, expiry; signing out deletes the row |
| email_tokens | token_hash, user_id, purpose (verify, recover), expiry; deleted when used or replaced |
| invitations | token_hash, role, created_by, expiry, used_at, used_by; one link opens one account |
| outbox | kind, payload, attempts, available_at, failed_at, last_error; written with the change it follows |
| api_tokens | token_hash, user_id, name, scopes, expiry, revoked_at; used by MCP clients |
| user_preferences | user_id, household_size, locale, dietary exclusions, appliances, messaging_policy |
| follows | follower_id, followed_id, unique pair, no self-follow |
| blocks | blocker_id, blocked_id, unique pair |
| comments | recipe_id, author_id, body, parent_id optional, moderation_status |
| reactions | recipe_id, user_id, type, unique relevant tuple |
| conversations | participant pair or membership model, status, timestamps |
| conversation_members | conversation_id, user_id, last_read cursor, unique pair |
| messages | conversation_id, sender_id, body, status, idempotency_key scoped to sender |
| notifications | user_id, type, resource reference, read_at |
| reports | reporter_id, target type/id, reason, status |
| moderation_actions | actor_id, target, action, reason, timestamps |

A conversation must enforce membership and block/recipient-policy checks on every send. Define whether unfollowing freezes future messages; recommended default is no new sends if required follow relationship no longer exists, with authorized history retained per policy.

## Recipe catalog

| Table | Important fields / constraints |
|---|---|
| countries | ISO code, name, continent; filled by the migrations |
| terms | kind (cuisine, region, specialty), slug, name, country_code; one table, because the three are searched and linked in the same way |
| recipes | id, owner_id nullable for licensed source, unique slug that never changes, published_version_id, published_at, retracted_at |
| recipe_versions | recipe_id, revision, title, description, language, origin; servings, prep/cook/total minutes and difficulty are null when unknown; parent_version_id comes with F12 |
| recipe_sources | version_id, title, url, attribution, license, license_url, revision, retrieved_at, changes; required for an import, refused otherwise |
| ingredients | slug, common name; allergen tags and their review come with Phase 2 |
| recipe_ingredients | version_id, position, section, ingredient_id, quantity and quantity_max (decimals), unit, name, note, text; without a quantity only the text is shown |
| recipe_steps | version_id, position, instruction, duration_seconds |
| recipe_search | recipe_id, document (weighted words without accents), names (for close spellings); written in the transaction that publishes, rebuilt by `python -m app.manage reindex` |
| recipe_countries, recipe_terms | version links; the countries keep their order |
| recipe_equipment | version_id, appliance/equipment reference; comes with F12 |
| media_assets | owner_id, folder (random), status, width, height |
| recipe_photos | version_id, media_id, alt_text, rights, attribution, license, license_url, source_url |
| recipe_drafts | recipe_id, content (JSON), revision, status, note, media_id, submitted_version_id; the only words that a cook can change |
| recipe_reviews | recipe_id, title, reviewer_id, decision, note; kept when the recipe is deleted |
| favorites | user_id, recipe_id unique pair |
| collections | user_id, name unique for its owner; always private |
| collection_items | collection_id, recipe_id unique pair, created_at |

Draft changes must not silently overwrite a published version. Publishing is transactional; readers see the previously published revision until the new one passes validation. A derivative recipe stores the parent revision and appropriate attribution.

## Rights, ingestion and RAG

| Table | Important fields / constraints |
|---|---|
| sources | domain/provider, rights policy, approved scopes, review status |
| source_documents | source_id, canonical_url, content hash, permitted excerpt/text reference, author, license, attribution, fetched_at, status |
| ingest_jobs | source reference, idempotency key, stage/status, errors, attempt count |
| source_recipe_links | document_id, recipe_version_id, provenance type |
| retrieval_chunks | chunk_id, recipe_version/document_id, text, chunk kind, locale, content_hash, embedding_version; no copy of visibility |
| embeddings | chunk_id, model/version, vector of configured dimension |
| assistant_threads | user_id, title, current constraints, timestamps; distinct from private-message conversations |
| ai_runs | thread_id, user_id, trace id, request class, model/prompt versions, latency, usage, status |
| ai_outputs | run_id, structured output reference, provenance, validation status |
| outbox | event type, resource IDs, payload, status, attempts; covers indexing, notifications and deletion cleanup |

Do not retain raw third-party page text if rights do not permit it. Use versioned embeddings or separate index generations when model dimensions change; never mix incompatible models in one similarity calculation.

## Household

| Table | Important fields / constraints |
|---|---|
| pantry_items | user_id, ingredient_id/name, quantity/unit, optional expiry, location |
| meal_plans | user_id, date range, status |
| meal_plan_entries | plan_id, date, meal slot, recipe/version, portions |
| shopping_lists | user_id, name/status |
| shopping_items | list_id, ingredient/name, quantity/unit, purchased, source references |

## Integrity and lifecycle

- `content_origin` is set by the server and stays with every later revision: an edited AI recipe remains labeled as AI-generated.
- An allergen check returns contains, none recorded or unknown. An ingredient line without a reviewed `ingredient_id` is always unknown.
- Unique normalized emails/handles; avoid leaking account existence in recovery response.
- Use decimal quantities and explicit unit dimensions. Convert only compatible units unless a documented ingredient-specific density exists.
- Record recipe source and origin independently from creator ownership.
- Use constraints and transaction locks for duplicate follows, favorites, publishing and message idempotency.
- Keep immutable audit events for sensitive operations without logging full private contents.
- Soft-hide moderated content immediately; schedule authorized deletion and purge dependent indexes/media/caches.
- Index foreign keys and hot query paths; use cursor pagination for feed, messages and recipe listing.
- Use example seed fixtures authored for the project; do not scrape content during setup.
