# Data model and persistence

Use UUID primary keys for domain objects, UTC timestamps, foreign keys, transactional migrations and explicit uniqueness/ownership constraints. The schema below is conceptual; confirm cardinalities and migration strategy before coding.

## Accounts and community

| Table | Important fields / constraints |
|---|---|
| users | id, normalized unique email, password_hash, status, role, email_verified_at, created_at |
| profiles | user_id unique, handle unique, display_name, biography; later avatar_media_id |
| sessions | token_hash, user_id, expiry; signing out deletes the row |
| second_factors | user_id, secret (encrypted with `APP_SECRET_KEY`), confirmed, last_step (no code works twice), recovery_hashes |
| email_tokens | token_hash, user_id, purpose (verify, recover), expiry; deleted when used or replaced |
| erased_accounts | user_id, erased_at; the numbers of deleted accounts, kept 60 days because backups live 30 |
| invitations | token_hash, role, created_by, expiry, used_at, used_by; one link opens one account |
| outbox | kind, payload, attempts, available_at, failed_at, last_error; written with the change it follows |
| api_tokens | token_hash, user_id, name, scopes, expiry, last_used_at; revoking deletes the row |
| user_preferences | user_id, household_size, excluded_groups, excluded_foods, appliances; the language and the measures are kept by the browser |
| follows | follower_id, followed_id unique pair, never oneself |
| blocks | blocker_id, blocked_id unique pair; acts in both directions |
| community_settings | user_id, messages_from (nobody, followers); no row means nobody |
| comments | recipe_id, author_id, body, edited_at, hidden_at; no answer to an answer |
| reactions | recipe_id, user_id, kind (loved, cooked), unique together |
| conversations | first_id, second_id, unique pair in order, updated_at |
| conversation_reads | conversation_id, user_id, read_at |
| messages | conversation_id, sender_id, request_key unique for its sender, body, hidden_at; never changed |
| notifications | user_id, kind, actor_id, recipe_id, read_at, and no text; one unread line for the same event |
| muted_notifications | user_id, kinds |
| reports | reporter_id, target, target_id, person_id, excerpt (the words at that time), reason, note, closed_at; one open report for the same person and thing |
| moderation_actions | moderator_id, action, target, target_id, person_id, excerpt, note; rows are only added |
| appeals | action_id, body, closed_at; one for each decision |

Every send checks again that the follower still follows, that the recipient still accepts and that nobody blocks. When one of these ends, both can read the conversation and neither can write.

## Recipe catalog

| Table | Important fields / constraints |
|---|---|
| countries | ISO code, name, continent; filled by the migrations |
| terms | kind (cuisine, region, specialty), slug, name, country_code; one table, because the three are searched and linked in the same way |
| recipes | id, owner_id nullable for licensed source, unique slug that never changes, published_version_id, published_at, retracted_at |
| recipe_versions | recipe_id, revision, title, description, language, origin; servings, prep/cook/total minutes, difficulty and course (the kind of dish) are null when unknown, until an AI estimates them: `estimated` then names servings, time, difficulty or course; parent_version_id is the version that this one adapts |
| recipe_sources | version_id, title, url, attribution, license, license_url, revision, retrieved_at, changes; required for an import, refused otherwise |
| ingredients | slug, common name; allergens are read from `app/modules/catalog/foods.txt` |
| recipe_ingredients | version_id, position, section, ingredient_id, quantity and quantity_max (decimals), unit, name, note, text; without a quantity only the text is shown |
| recipe_steps | version_id, position, instruction, duration_seconds |
| recipe_search | recipe_id, document (weighted words without accents), names (for close spellings, with a trigram index), foods, words and groups (what the ingredient lines hold); written in the transaction that publishes, rebuilt by `python -m app.manage reindex` |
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
| import_items | page unique, country_code, status (waiting, staged, refused), reason, content_hash unique, recipe_id, requested_by; the retries belong to the outbox |
| retrieval_chunks | version_id, model, kind (overview, ingredients, method), text, embedding (384 numbers); one row per part and per model, and no copy of visibility |
| assistant_threads | user_id, title, timestamps; distinct from private-message conversations |
| ai_runs | thread_id, user_id, request_key, kind, question, options, parent_version_id, status, stage, checked result, error, saved_recipe_id |
| ai_calls | run_id, task, model, prompt version, outcome, tokens, cost, latency; no text, and kept without its run when the conversation is deleted, for the budget |
| pantry_photos | user_id, kind (shelf, receipt), status, foods (JSON), receipt (JSON: shop, day, currency), error; the file goes once it is read, the row after one day |
| recipe_translations | version_id and language, unique together; status, content (JSON), error; a new version of a recipe starts without translation |
| outbox | event type, resource IDs, payload, status, attempts; covers indexing, notifications and deletion cleanup |

Do not retain raw third-party page text if rights do not permit it. Use versioned embeddings or separate index generations when model dimensions change; never mix incompatible models in one similarity calculation.

## Household

| Table | Important fields / constraints |
|---|---|
| pantry_items | user_id, name, key (its words in the singular), quantity, unit, expires_on; unique user, key, unit and date, so the same thing grows |
| meal_plan_entries | user_id, recipe_id, day, slot (breakfast, lunch, dinner, snack), servings; null when the recipe does not say how many it serves; batch_id, cooked_on and kept (fridge, freezer) when it was cooked for several meals (F54) |
| family_books, family_book_recipes | user_id, title, dedication, with_notes; the recipes and their order (F57). The PDF is never stored |
| shopping_lists | user_id, name |
| cooked_meals | user_id, recipe_id (empty once the recipe is gone), title, cooked_on, rating, note, next_time |
| shops | user_id, name, place, country, currency; 10 at most for each person |
| shop_prices | shop_id, key, food, product, price, quantity, unit, loose, basis (shop, other), source, found_by (person, program, assistant, receipt), found_on; unique shop and key |
| homes, home_members | name, link_hash, link_until; user_id is the key of a member, so that nobody lives twice |
| home_votes, home_vote_dishes, home_ballots | home_id, user_id, day, closes_at, announced_at; one ballot for each person |
| kitchen_requests | user_id, kind (photo, story, rescue, prices), question, status, answer (JSON), error, saved_recipe_id |
| shopping_items | list_id, name, quantity, unit, sources (titles), at_home (pantry, staple: to check, not to buy), bought |

`user_preferences.personal_suggestions` is the consent to suggestions made from favorites, collections, reactions and follows. It is false until the person agrees.

## How long it is kept

`app/sitewide/privacy/retention.py` holds the delays, and the worker applies them every hour. A test compares them with the privacy page.

| What | Until |
|---|---|
| Account, words, lists, messages | the person deletes them |
| Photo of a pantry | it was read; its list and any leftover file go after 1 day |
| Told or photographed recipe, call for help, search for prices | 7 days; the photo goes once it is read |
| Conversation with the assistant | 180 days after the last question |
| News | 90 days |
| Closed reports, decisions | 1 year, 2 years |
| Costs of the model, without words | 400 days |
| Background work that was given up, unused invitations | 30 days |

Deleting an account removes its rows, its recipes and its files. Decisions of moderation stay without a name and without the words. The number of the account stays for 60 days, so that the deletion is repeated after a backup is restored. `test_export.py` fails when a new table names a person and is neither exported nor explained.

## Integrity and lifecycle

- `content_origin` is set by the server and stays with every later revision: an edited AI recipe remains labeled as AI-generated.
- An allergen check returns contains, none recorded or unknown. A line is unknown when a word of it is not in the checked list, or when the food changes from one maker to the next.
- Unique normalized emails/handles; avoid leaking account existence in recovery response.
- Use decimal quantities and explicit unit dimensions. Convert only compatible units unless a documented ingredient-specific density exists.
- Record recipe source and origin independently from creator ownership.
- Use constraints and transaction locks for duplicate follows, favorites, publishing and message idempotency.
- Keep immutable audit events for sensitive operations without logging full private contents.
- Soft-hide moderated content immediately; schedule authorized deletion and purge dependent indexes/media/caches.
- Index foreign keys and hot query paths; use cursor pagination for feed, messages and recipe listing.
- Use example seed fixtures authored for the project; do not scrape content during setup.
