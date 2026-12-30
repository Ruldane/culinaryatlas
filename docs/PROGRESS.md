# Implementation progress

Status: Phase 0 was approved by the owner on 2026-12-28 and merged into main. The [Phase 1 plan](delivery/PHASE-1-PLAN.md) was approved the same day; the owner approved the design of slices 1 to 4 at checkpoint A ([report](delivery/reports/2026-12-28-phase-1-checkpoint-a.md)). The same day the owner asked for the rest of the project without stopping at the phase gates: see [CHOICES](delivery/CHOICES.md). "Built" means finished and tested, not yet reviewed by the owner.

## Phases

- [x] Phase 0: Owner approval and working scaffold
- [ ] Phase 1: Recipe catalog and discovery
- [ ] Phase 2: RAG, AI assistant and MCP
- [ ] Phase 3: Community
- [ ] Phase 4: Household and optional advanced AI
- [ ] Phase 5: Release hardening

## Feature tracker

For each feature, check only after implementation, required tests, docs and acceptance review are complete. Add links to test files/reports as work progresses.

- [x] F01 Account and profile: [API tests](../backend/tests/features/accounts), [screen tests](../frontend/src/pages/accounts/accounts.test.tsx), [browser journey](../frontend/tests/e2e/accounts.spec.ts).
- [x] F02 Worldwide cuisine atlas: [API tests](../backend/tests/features/catalog/test_search.py), [screen tests](../frontend/src/pages/atlas/atlas.test.tsx), [browser journey](../frontend/tests/e2e/atlas.spec.ts).
- [x] F03 Recipe discovery: [API tests](../backend/tests/features/catalog/test_search.py), [screen tests](../frontend/src/pages/recipes/search.test.tsx), [browser journey](../frontend/tests/e2e/atlas.spec.ts).
- [x] F04 Recipe detail/cooking mode: [quantity rules](../frontend/src/features/recipes/quantity.test.ts), [recipe screen](../frontend/src/pages/recipes/recipe.test.tsx), [cooking mode](../frontend/src/pages/recipes/cooking.test.tsx), [browser journey](../frontend/tests/e2e/cooking.spec.ts).
- [ ] F05 Recipe creation/publishing, built: [drafts](../backend/tests/features/studio/test_drafts.py), [approval](../backend/tests/features/studio/test_reviews.py), [editor](../frontend/src/pages/studio/editor.test.tsx), [approval screens](../frontend/src/pages/admin/reviews.test.tsx), [browser journey](../frontend/tests/e2e/studio.spec.ts).
- [ ] F06 Media, built: [upload](../backend/tests/features/media/test_upload.py), [visibility](../backend/tests/features/media/test_visibility.py), [photo on the plate](../frontend/src/pages/recipes/recipe.test.tsx), [upload journey](../frontend/tests/e2e/studio.spec.ts).
- [ ] F07 Favorites and collections, built: [API tests](../backend/tests/features/library/test_library.py), [screen tests](../frontend/src/pages/library/library.test.tsx), [browser journey](../frontend/tests/e2e/library.spec.ts).
- [ ] F08 Authorized ingestion, built: [API tests](../backend/tests/features/imports/test_imports.py), [source tests](../backend/tests/unit/test_wikimedia.py), [screen tests](../frontend/src/pages/admin/imports.test.tsx), [browser journey](../frontend/tests/e2e/imports.spec.ts).
- [ ] F09 Conversational RAG, built with a fake model: [search tests](../backend/tests/features/ai/test_retrieval.py), [measures](DECISIONS.md#search-by-meaning-phase-2), [conversation tests](../backend/tests/features/ai/test_assistant.py), [life of a run](../backend/tests/features/ai/test_runs.py), [screen tests](../frontend/src/pages/assistant/assistant.test.tsx), [browser journey](../frontend/tests/e2e/assistant.spec.ts).
- [ ] F10 Ingredient matching, built: [food list](../backend/tests/unit/test_foods.py), [API tests](../backend/tests/features/household/test_matching.py), [screen tests](../frontend/src/pages/household/household.test.tsx), [browser journey](../frontend/tests/e2e/household.spec.ts).
- [ ] F11 Original recipe generation, built with a fake model: [API tests](../backend/tests/features/ai/test_written_recipes.py), [safety rules](../backend/tests/unit/test_safety.py).
- [ ] F12 Adaptation and substitutions, built with a fake model: [API tests](../backend/tests/features/ai/test_written_recipes.py), [browser journey](../frontend/tests/e2e/assistant.spec.ts).
- [ ] F13 Creator following, built: [API tests](../backend/tests/features/community/test_people.py), [screen tests](../frontend/src/pages/community/community.test.tsx), [browser journey](../frontend/tests/e2e/community.spec.ts).
- [ ] F14 Feed, built: [API tests](../backend/tests/features/community/test_people.py), [screen tests](../frontend/src/pages/community/community.test.tsx), [browser journey](../frontend/tests/e2e/community.spec.ts).
- [ ] F15 Comments/reactions, built: [API tests](../backend/tests/features/community/test_comments.py), [screen tests](../frontend/src/pages/community/community.test.tsx), [browser journey](../frontend/tests/e2e/community.spec.ts).
- [ ] F16 Private messaging, built: [API tests](../backend/tests/features/community/test_messages.py), [screen tests](../frontend/src/pages/messages/messages.test.tsx), [browser journey](../frontend/tests/e2e/community.spec.ts).
- [ ] F17 Moderation, built: [API tests](../backend/tests/features/community/test_moderation.py), [screen tests](../frontend/src/pages/admin/moderation.test.tsx), [browser journey](../frontend/tests/e2e/community.spec.ts).
- [ ] F18 Pantry, built: [API tests](../backend/tests/features/planning/test_pantry.py), [screen tests](../frontend/src/pages/planning/planning.test.tsx), [browser journey](../frontend/tests/e2e/planning.spec.ts).
- [ ] F19 Meal planning and shopping, built: [API tests](../backend/tests/features/planning/test_plan.py), [amounts](../backend/tests/unit/test_amounts.py), [screen tests](../frontend/src/pages/planning/planning.test.tsx), [browser journey](../frontend/tests/e2e/planning.spec.ts).
- [ ] F20 Household preferences, built: [API tests](../backend/tests/features/household/test_preferences.py).
- [ ] F21 Notifications, built: [API tests](../backend/tests/features/community/test_notifications.py), [screen tests](../frontend/src/pages/community/community.test.tsx), [browser journey](../frontend/tests/e2e/community.spec.ts).
- [ ] F22 Pantry photo, built with a fake model: [API tests](../backend/tests/features/ai/test_photos.py), [screen tests](../frontend/src/pages/planning/photo.test.tsx), [browser journey](../frontend/tests/e2e/reading.spec.ts).
- [ ] F23 Localization, built with a fake model: [translation tests](../backend/tests/features/ai/test_translations.py), [languages](../frontend/src/i18n/i18n.test.ts), [measures](../frontend/src/features/recipes/measures.test.ts), [screen tests](../frontend/src/features/reading/reading.test.tsx), [browser journey](../frontend/tests/e2e/reading.spec.ts).
- [ ] F24 Voice cooking, built with a fake voice: [screen tests](../frontend/src/features/voice/voice.test.tsx), [browser journey](../frontend/tests/e2e/reading.spec.ts).
- [ ] F25 Recommendations, built: [API tests](../backend/tests/features/planning/test_suggestions.py), [screen tests](../frontend/src/pages/planning/planning.test.tsx), [browser journey](../frontend/tests/e2e/planning.spec.ts).
- [ ] F26 Product MCP, built: [setup and tools](ai/MCP.md), [server tests](../mcp/tests), [token tests](../backend/tests/features/accounts/test_api_tokens.py), [household tests](../backend/tests/features/accounts/test_household_tokens.py), [browser journey](../frontend/tests/e2e/mcp.spec.ts).
- [ ] F27 Cooking journal, F28 Culinary passport, built: [API tests](../backend/tests/features/journal), [screen tests](../frontend/src/pages/journal/journal.test.tsx), [browser journey](../frontend/tests/e2e/living.spec.ts).
- [ ] F29 Family recipe card, F30 Told recipe, F31 Dish rescue, built: [API tests](../backend/tests/features/ai/test_kitchen_help.py), [screen tests](../frontend/src/pages/journal/journal.test.tsx).
- [ ] F32 Dinners against waste, F33 Next purchase, built: [API tests](../backend/tests/features/ideas/test_pantry_ideas.py), [screen tests](../frontend/src/pages/ideas/ideas.test.tsx).
- [ ] F34 A table for everyone, F36 Cousins, built: [API tests](../backend/tests/features/ideas/test_table_and_cousins.py), [screen tests](../frontend/src/pages/ideas/ideas.test.tsx).
- [ ] F35 Everything hot at once, built: [rules](../backend/tests/unit/test_timeline.py), [API tests](../backend/tests/features/ideas/test_timeline_page.py), [browser journey](../frontend/tests/e2e/living.spec.ts).
- [ ] F37 Dinner together, built: [API tests](../backend/tests/features/dinners), [screen tests](../frontend/src/pages/dinners/dinners.test.tsx), [MCP tests](../mcp/tests/test_dinners.py), [browser journey](../frontend/tests/e2e/wonders.spec.ts).
- [ ] F38 Edible postcards, built: [API tests](../backend/tests/features/postcards), [screen tests](../frontend/src/pages/postcards/postcards.test.tsx), [MCP tests](../mcp/tests/test_postcards.py), [browser journey](../frontend/tests/e2e/wonders.spec.ts).
- [ ] F39 The time machine, built: [dates and sources](../backend/app/modules/timetravel/arrivals.json), [API tests](../backend/tests/features/timetravel), [screen tests](../frontend/src/pages/time/time.test.tsx), [MCP tests](../mcp/tests/test_timetravel.py), [browser journey](../frontend/tests/e2e/wonders.spec.ts).
- [ ] F40 The dish of your life, built: [API tests](../backend/tests/features/ai/test_memories.py), [screen tests](../frontend/src/pages/memories/memories.test.tsx), [MCP tests](../mcp/tests/test_memories.py), [browser journey](../frontend/tests/e2e/wonders.spec.ts).
- [ ] F41 Around the world in 80 dinners, built: [API tests](../backend/tests/features/journeys), [screen tests](../frontend/src/pages/journeys/journeys.test.tsx), [MCP tests](../mcp/tests/test_journeys.py), [browser journey](../frontend/tests/e2e/wonders.spec.ts).
- [ ] F42 The duel of the grandmothers, built: [API tests](../backend/tests/features/duels), [screen tests](../frontend/src/pages/duels/duels.test.tsx), [MCP tests](../mcp/tests/test_duels.py), [browser journey](../frontend/tests/e2e/wonders.spec.ts).
- [ ] F43 The weather on the plate, built: [climate table](../backend/app/modules/weather/climate.LICENSE.md), [API tests](../backend/tests/features/weather), [screen tests](../frontend/src/pages/weather/weather.test.tsx), [MCP tests](../mcp/tests/test_weather.py), [browser journey](../frontend/tests/e2e/wonders.spec.ts).
- [ ] F44 A restaurant for one evening, built: [API tests](../backend/tests/features/suppers), [screen tests](../frontend/src/pages/suppers/suppers.test.tsx), [MCP tests](../mcp/tests/test_restaurants.py), [browser journey](../frontend/tests/e2e/evenings.spec.ts).
- [ ] F45 The ghost recipe, built: [API tests](../backend/tests/features/ghosts), [screen tests](../frontend/src/pages/ghosts/ghosts.test.tsx), [MCP tests](../mcp/tests/test_ghosts.py), [browser journey](../frontend/tests/e2e/evenings.spec.ts).
- [ ] F46 The capsule, built: [API tests](../backend/tests/features/capsules), [screen tests](../frontend/src/pages/capsules/capsules.test.tsx), [MCP tests](../mcp/tests/test_capsules.py), [browser journey](../frontend/tests/e2e/evenings.spec.ts).
- [ ] F47 What the basket costs, built: [rules](../backend/tests/unit/test_pricing.py), [API tests](../backend/tests/features/shops/test_shops.py), [search tests](../backend/tests/features/ai/test_price_search.py), [screen tests](../frontend/src/pages/basket/shop.test.tsx), [MCP tests](../mcp/tests/test_shops.py), [browser journey](../frontend/tests/e2e/shops.spec.ts).
- [ ] F48 The shared home and F49 the vote of the evening, built: [API tests](../backend/tests/features/homes), [vote tests](../backend/tests/features/votes), [screen tests](../frontend/src/pages/homes/homes.test.tsx), [MCP tests](../mcp/tests/test_homes.py), [browser journey](../frontend/tests/e2e/homes.spec.ts).
- [ ] F50 The evening before, built: [rules and API tests](../backend/tests/features/reminders), [screen tests](../frontend/src/pages/planning/reminders.test.tsx), [MCP tests](../mcp/tests/test_household.py), [browser journey](../frontend/tests/e2e/reminders.spec.ts).
- [ ] F51 The site in the pocket, built: [screen tests](../frontend/src/pages/pocket/pocket.test.tsx), [token tests](../backend/tests/features/accounts/test_household_tokens.py), [browser journey without network](../frontend/tests/e2e/pocket.spec.ts).
- [ ] F52 The till receipt and F53 what a plate costs, built: [API tests](../backend/tests/features/shops/test_receipts.py), [screen tests](../frontend/src/pages/planning/receipt.test.tsx), [MCP tests](../mcp/tests/test_receipts.py), [browser journey](../frontend/tests/e2e/receipt.spec.ts).
- [ ] F54 Cook once, eat all week, built: [rules and API tests](../backend/tests/features/batches), [screen tests](../frontend/src/pages/planning/batch.test.tsx), [MCP tests](../mcp/tests/test_batches.py), [browser journey](../frontend/tests/e2e/batch.spec.ts).
- [ ] F55 Little chefs and F56 the school of gestures, built: [rules and API tests](../backend/tests/features/lessons), [screen tests](../frontend/src/features/gestures/gestures.test.tsx), [MCP tests](../mcp/tests/test_lessons.py), [browser journey](../frontend/tests/e2e/lessons.spec.ts).
- [ ] F57 The family book, built: [API and printing tests](../backend/tests/features/books), [screen tests](../frontend/src/pages/journal/book.test.tsx), [MCP tests](../mcp/tests/test_books.py), [browser journey](../frontend/tests/e2e/book.spec.ts).
- [ ] Basket and PDF, classics of the world, living site, built: [screen tests](../frontend/src/pages/basket/basket.test.tsx), [classics tests](../backend/tests/unit/test_classics.py), [browser journey](../frontend/tests/e2e/living.spec.ts).

## Latest evidence

- 2026-12-30, clean boundaries and one design system ([plan](delivery/PLAN-CLEAN-DESIGN.md)): 1,444 server and MCP tests, the screen tests, types, lint and the build passed. All the pages were photographed at 1440, 390 and 320 px, without overflow or page error. In the last full run, 193 browser journeys of 194 passed on desktop and phone; the import journey went over its 20 seconds on a busy computer, then passed 8 times of 8. An earlier run found a red text at 4.39 of contrast on the new warm ground: the accent is a little darker, and a test now measures it on every ground. Not done: the pictures of the README still show the old menu, and nobody but the author has judged the new design.
- 2026-12-29, F52 to F57: the 15 steps of `scripts/check.py` passed, all browser journeys on desktop and phone included. `scripts/check_security.py` then found two invented links in a test of F48; they are named in `.gitleaksignore`. Reading a receipt was never tried with the real model.
- 2026-12-29, F48 to F51: 14 of the 15 steps of `scripts/check.py` passed. In the last one, 179 browser tests of 180 passed: the vote journey chose the recipe of another test, whose author closed the account meanwhile. The journey now votes for a lasting dish (6 of 6), a server test covers a dish that disappears, and `scripts/check_security.py` passed.
- F48 to F57: choices and limits in [CHOICES-4](delivery/CHOICES-4.md).
- F47: every check of `scripts/check.py` and `scripts/check_security.py` passed on 2026-12-29. In an earlier run on a busy computer, two migration tests went over their 30 seconds; alone they take 2 to 6. One real search found 4 prices of 4. Choices and limits: [CHOICES-3](delivery/CHOICES-3.md).
- [Ten wonders report](delivery/reports/2026-12-29-ten-wonders.md): F37 to F46, and nearly every feature as a tool for programs.
- F44 to F46: API, screen, MCP and browser journeys passed on 2026-12-29, on desktop and phone. Choices and limits: [CHOICES-3](delivery/CHOICES-3.md).
- F41 to F43: API, screen, MCP and browser journeys passed on 2026-12-29, on desktop and phone. Choices and limits: [CHOICES-3](delivery/CHOICES-3.md).
- F39: dates read twice for the most visible ones, tests and browser journeys passed. Choices and limits: [CHOICES-3](delivery/CHOICES-3.md).
- F37 and F38: every check of `scripts/check.py` and `scripts/check_security.py` passed on 2026-12-29, browser journeys on desktop and phone included. Choices: [CHOICES-3](delivery/CHOICES-3.md).
- [My kitchen](delivery/reports/2026-12-29-kitchen.md): two views, and a help in each of the 17 tools.
- [More recipes and filters](delivery/reports/2026-12-29-more-recipes.md): 525 more dishes, estimates and the new recipe search.
- [Living atlas report](delivery/reports/2026-12-29-living-atlas.md): F27 to F36, the basket, the first 823 classics and the animations.
- [Launch report](delivery/LAUNCH.md): what is ready, what is not, and what only the owner can do.
- [First real answers](delivery/reports/2026-12-29-real-answers.md): what the real model gave, its time and its cost.
- [Phase 5 report](delivery/reports/2026-12-29-phase-5.md): security, production, measures, browsers and scans.
- [Phase 4 report](delivery/reports/2026-12-28-phase-4.md): F18 to F20 and F22 to F25, gate evidence and limits.
- [Phase 3 report](delivery/reports/2026-12-28-phase-3.md): F13 to F17 and F21, gate evidence and limits.
- [Phase 2 report](delivery/reports/2026-12-28-phase-2.md): F09 to F12 and F26, gate evidence, and what waits for the key.
- [Phase 1 report](delivery/reports/2026-12-28-phase-1.md): F01 to F08, gate evidence, the real import and its limits.
- [Phase 0 report](delivery/reports/2026-12-28-phase-0.md): scope, commands, results and limits.

## Open issues

- The imported recipes and the classics wait for the owner at `/admin/reviews`. Nobody has cooked them.
- Real AI was measured on a few requests only, never on a photo, and stays reserved to administrators until the owner opens it.
- The rest is in the [launch report](delivery/LAUNCH.md).

Archive detailed completed slice reports in docs/delivery/reports/ as separate focused Markdown files rather than growing this tracker indefinitely.
