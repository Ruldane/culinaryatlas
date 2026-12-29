# Per-feature automated testing strategy

## Required layers

| Layer | Tooling | Responsibility |
|---|---|---|
| Backend unit | pytest | Domain rules, validation, permissions, algorithms, adapters |
| Backend integration/API | pytest + HTTPX + real isolated PostgreSQL/pgvector/Redis | API contract, DB constraints, transactions, jobs, authorization |
| Frontend unit/component | Vitest + React Testing Library + MSW | Rendering, events, forms, state, API error/loading/empty states |
| E2E | Playwright | Critical full-stack user journeys in Dockerized test environment |
| Accessibility | axe with component/Playwright checks + manual review | Keyboard, names, focus, contrast and motion |
| AI quality | pytest evaluation harness + approved real provider runs | Retrieval, citations, constraints, regression and safety |
| MCP | pytest / SDK-compatible test client | Tool schema, authorization, behavior and errors |

Every feature must map to a test checklist. Do not demand redundant browser tests for internal-only behavior, but all user-facing features require component coverage and relevant end-to-end coverage. Add tests for each new branch and reported defect.

## Feature acceptance test matrix

U = unit; I = integration/API; C = frontend component; E = Playwright end-to-end; Q = AI evaluation. Include explicit negative tests for every applicable feature.

| ID | Coverage | Minimum cases |
|---|---|---|
| F01 | U/I/C/E | Register/verify/login/logout/recover; expired session; duplicate email; forbidden profile edit; invalid form |
| F02 | U/I/C/E | Country → region/cuisine browse; multiple geography tags; empty country; keyboard map/list |
| F03 | U/I/C/E | Keyword, ingredients, multi-filters, stable pagination; no results; malformed filter; hidden content absent |
| F04 | U/I/C/E | Recipe details, portion/unit math, timer start/pause/reset, steps and origin badge; invalid servings |
| F05 | U/I/C/E | Draft/edit/publish, published revision preserved; required fields; unauthorized edit; duplicate submission |
| F06 | U/I/C/E | Valid upload/preview, file size/type, broken upload, signed URL policy, alt text and metadata |
| F07 | U/I/C/E | Save/unsave, collection CRUD, concurrent duplicate save, private collection isolation |
| F08 | U/I/C/E | Approved ingestion, duplicate rejection, failed/retried job, review publish, source retraction, unauthorized fetch |
| F09 | U/I/C/E/Q | Grounded answer, citation IDs, hidden record excluded, injection attempt, no-match, streaming/reconnect, provider failure |
| F10 | U/I/C/E/Q | Ingredient aliases, available/missing list, portions/time/exclusion filters, partial match and ambiguity |
| F11 | U/I/C/E/Q | Valid original draft, explicit generated badge, invalid model schema, repair/fallback, no automatic publication |
| F12 | U/I/C/E/Q | Appliance/ingredient adaptation, parent provenance, original unchanged, exclusion uncertainty and invalid changes |
| F13 | U/I/C/E | Follow/unfollow, duplicate/self-follow, block interaction and follower state across reload |
| F14 | U/I/C/E | Feed from followed creator, order/pagination, hidden/deleted content, empty feed |
| F15 | U/I/C/E | Comment/reaction CRUD, unauthorized modification, duplicate reaction, safe rendering/report |
| F16 | U/I/C/E | Two-user allowed messaging, recipient opt-out, not-following, blocking/unfollow, non-member access, duplicate send |
| F17 | U/I/C/E | Report → admin queue → decision, role checks, audit event, immediate hiding, appeal/review state |
| F18 | U/I/C/E | Pantry CRUD, quantity/expiry validation, household ownership, duplicate items and empty state |
| F19 | U/I/C/E/Q | Plan entries, scaled quantities, shopping aggregation, incompatible unit kept separate, manual corrections |
| F20 | U/I/C/E | Save appliance/household/exclusions, privacy, invalid inputs, assistant respects confirmed preferences |
| F21 | U/I/C/E | Notification creation/read, duplicate prevention, permission, opted-out notifications |
| F22 | U/I/C/E/Q | Image upload/extraction, confirmation, low-confidence label, invalid image; no expiry/safety assertion |
| F23 | U/I/C/E/Q | Locale switch, translated revision, units, original preserved, provider fallback |
| F24 | U/I/C/E/Q | Start/stop voice, consent, next step, unsupported browser and manual fallback; mock speech APIs in CI |
| F25 | U/I/C/E/Q | Ranking, preference changes, opt-out, private scope, cold start and explainability |
| F26 | U/I | MCP discovery/tool call, scoped auth, no source hallucination, denied tool, bad schema, timeout |
| F27 | I/C/E | Write, change, delete; the recipe recalls the last time; another person sees nothing |
| F28 | I/C/E | One stamp for each country, continents, no stamp for a hidden recipe |
| F29, F30 | I/C/Q | Doubts kept, original words kept, draft saved once, unreadable photo, spent budget |
| F31 | I/C/Q | Throw away first, step of the recipe, unsafe advice refused |
| F32, F33 | I/C | Dates first, exclusions, nothing planned without a yes |
| F34 | I/C/E | Several guests, smallest change, names never sent |
| F35 | U/I/C/E | Hands on one dish at a time, estimates labeled |
| F36 | I/C | Other countries only, shared foods named |
| F37 | U/I/C/E | One clock, link without account, new link closes the old one, another person sees nothing, bounds of time and steps |
| F38 | I/C/E | Opened by a button, opened once for the sender, thrown away, no link inside, recipe withdrawn, 90 days |
| F39 | U/I/C/E | Every date has a source, every country one region, unknown foods said, hidden recipes left out |
| F40 | I/C/E/Q | Questions then a dish, invented recipes dropped, last round guesses, answers fit the questions, private |
| F41 | U/I/C/E | Road without a double, journal counted from the departure, one journey each, notebook at any point, exclusions kept |
| F42 | U/I/C/E | Vote only with both dishes in the journal, hidden score, one vote each, closing day, two dishes meet once |
| F43 | U/I/C/E | Each sky finds a country that knows it, source always shown, values out of range refused |
| F44 | U/I/C/E | Seats never overbooked, no booking after the opening, guests read by the host alone, nothing to pay |
| F45 | U/I/C/E | The name never leaves the server before the end, spelling forgiven, exclusions respected, one ghost at a time |
| F46 | U/I/C/E | Nothing given before the day by the clock of the server, voice recognized by its bytes, file erased with the capsule and the account |
| F47 | U/I/C/E/Q | Packets rounded up, units that do not compare said, missing prices listed, own price kept, address really returned by the search, shop of another person refused |
| F48 | U/I/C/E | Link of one use, who reads and changes what, nothing private shared, leaving takes one's own rows, last person closes the home |
| F49 | U/I/C/E | Hidden score, one vote each, closing by the last vote or the hour, exclusions of everyone, winner told once |
| F50 | U/I/C/E | Real steps of the catalog, "better" is not "must", late meals said, told once, calendar file, freezer |
| F51 | C/E | Real browser without network: list, recipe and tick; the tick told later; everything erased at sign-out |
| F52 | I/C/E/Q | Nothing kept before a yes, link and impossible day dropped, a receipt is not a shelf, shop of another person refused, a fresh price not replaced by an old receipt |
| F53 | I/C/E | Part of a pack, price of one plate, missing foods said, staples not counted |
| F54 | U/I/C/E | Rice and fish one day, raw dishes refused, all portions bought once, a moved portion kept in another way, too long in the fridge refused, thawing told the evening before |
| F55 | U/I/C/E | Real steps of the catalog, unknown words are never a yes, a pan stays hot and meat stays raw in the next steps |
| F56 | U/C/E | Same gestures in both languages, one word for one gesture, text left unchanged, focus given back, arrows kept from the recipe behind |
| F57 | U/I/C/E | A recipe without a license stays out of the book of another person, notes only when asked, credits printed, page numbers that match, a token never prints |
| Basket | U/I/C/E | Units added, scaled servings, pantry left out, PDF in both languages, withdrawn recipe |
| Motion | C/E | Calm button kept, reduced motion of the device, contrast while things move |

## Phase 0 foundation coverage

| Behavior | Tests |
|---|---|
| Settings, readiness, logs, worker safety | backend/tests/unit |
| Probes, error envelope, request ID, contract drift | backend/tests/api |
| Migrations both ways and concurrent, real worker job | backend/tests/integration |
| Home, not found, crash, service states, contrast, globe | frontend/src/**/*.test.ts(x) |
| Full stack, keyboard, axe, overflow, reduced motion, headers | frontend/tests/e2e |
| Tool list, results, failures, stdio transport | mcp/tests |
| File-size gate | scripts/tests |

## Release coverage

| Behavior | Check |
|---|---|
| The browser journeys in Firefox, Safari's engine and an iPhone | `python scripts/check_browsers.py`: the browsers run in the container of Playwright, because Safari's engine does not start on every computer |
| Production: HTTPS, second factor, backup, destruction, restore, deleted accounts | `python scripts/rehearse_production.py` |
| Many recipes and many readers | [PERFORMANCE](PERFORMANCE.md) |
| Forgotten secrets, known flaws in the images | `python scripts/check_security.py` |
| Real answers of the model | `evaluate-assistant` and `evaluate-photos`, with the owner's key |

## Playwright implementation

- Tests grouped by domain: auth, atlas, recipes, assistant, studio, community, messaging, household, administration.
- Seed deterministic users: ordinary cook, creator, follower, stranger, moderator. Create original fixtures and independent run namespaces.
- Real API, DB, Redis and object storage in isolated Compose test stack; fake AI provider for deterministic responses.
- Use test data factories, fixtures, role-specific storage state (or isolated browser contexts) and accessible locators.
- Avoid arbitrary sleeps; assert visible state and network/DOM conditions. Use trace, screenshot and video on failure.
- Chromium, desktop and mobile, runs in `check.py`. Firefox and WebKit run before a release. A journey must not depend on the first recipe of a list: other journeys publish and remove recipes.
- Cover two browser contexts for messaging/following and authorization, negative cases including direct URL/API checks.
- Verify network errors, retry, loading, empty results, keyboard navigation and no layout overflow.
- Use axe on representative core screens; separately inspect motion and screenshot regressions.
- Never point E2E at production or use real personal credentials.

## Backend integration details

- Temporary real DB with pgvector and migration-to-head; rollback/clean fixtures per test strategy.
- Test permissions across users, invalid payloads, constraints, pagination, duplicate requests and concurrent writes.
- Test task retry and outbox/idempotency with Redis and workers; include media upload and ingestion workflow.
- Distinguish mocked unit tests from real database/API tests. Test auth and CSRF paths.
- Include migration smoke tests on empty DB and approved upgrade fixture.

## Frontend component details

Use Testing Library to test what users see/do, not internal implementation details. Use MSW for API responses (including timeout, 401/403/429/500), accessible input validation, optimistic rollback and render states. Test reduced motion behavior where relevant.

## CI gates

Suggested baseline: backend domain/application rules ≥85% line coverage, frontend feature logic ≥80%, overall coverage tracked without gaming. Coverage is supplementary; critical behaviors must have explicit assertions. Set agreed thresholds after baseline. All PRs run formatting, lint, type checks, unit/component and integration tests, contract drift, file-size check, build, and critical E2E. Release runs full E2E, multi-browser, accessibility, security and AI evaluation with approved provider budget.

Scripts must produce reproducible local commands (e.g. test:unit, test:integration, test:e2e) and actual reports. No silent retries masking flaky failures; quarantine requires owner-visible issue, reason and deadline.
