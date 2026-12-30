# Architecture decision log

The owner approved ADR 001 to 017 on 2026-12-28, with the amendments below, and confirmed 018 to 024 the same day at the Phase 0 gate. Keep completed ADRs in docs/architecture/adr/ as separate small files if needed; this index stays concise.

| ADR | Decision | Reason / alternative | Status |
|---|---|---|---|
| 001 | React + TypeScript + Vite | React required; Vite for independent SPA build | Accepted |
| 002 | FastAPI + Python modular monolith | Required stack; less complexity than immediate microservices | Accepted |
| 003 | PostgreSQL + pgvector + FTS | One transactional source of truth and hybrid RAG; dedicated search later if measured need | Accepted |
| 004 | Celery + Redis, isolated job/cache namespaces | Durable background processing with idempotent jobs; consider simpler queue if justified | Accepted |
| 005 | S3-compatible media storage | Local Docker and deployable abstraction; approve exact implementation and licensing | Accepted |
| 006 | Cookie sessions + CSRF; scoped MCP tokens | Browser security and separate client identity; confirm login/email provider and recovery | Accepted |
| 007 | Typed workflow orchestration instead of autonomous multi-agent swarm | Predictable costs, security, testability; evaluate framework only if warranted | Accepted |
| 008 | Generation and embedding adapters | Choose approved model API/local embeddings independently; benchmark cost and multilingual relevance | Accepted |
| 009 | Product MCP + developer Playwright MCP | User requires MCP; controlled product access and visual dev workflow | Accepted |
| 010 | English project and initial UI, localization-ready | Owner preference; possible translations later | Accepted |
| 011 | Living Culinary Atlas visual concept | Distinct original design; confirm tokens and motion with owner | Accepted |
| 012 | Follower + recipient policy for DMs, text-only initially | Prevent harassment; confirm unfollow/history policy | Accepted |
| 013 | Original/licensed corpus + review and provenance | Avoid unauthorized copying and untraceable generated claims | Accepted |
| 014 | ≤280 source lines / ≤250 Markdown lines | Small focused files; documented generated exceptions | Accepted |
| 015 | Full test matrix and owner phase gates | Reliable incremental implementation, transparent validation | Accepted |
| 016 | No mandatory paid non-AI services for local MVP | Minimize operational cost; external provider or production hosting needs approval | Accepted |
| 017 | Polling initially for messaging, real-time later | Simpler reliable MVP; evaluate UX need | Accepted |
| 018 | CSS Modules with design tokens, no Tailwind | SYSTEM.md allowed an equivalent; the editorial layouts are bespoke and one less tool is needed | Accepted |

## Amendments approved on 2026-12-28

- **004:** assistant runs execute in the worker and the API relays progress; one general `outbox` table.
- **005:** SeaweedFS (Apache 2.0) replaces MinIO, whose repository is archived and whose Docker Hub image is gone. Added in Phase 1.
- **006:** database tables for scoped API tokens and email tokens. The MCP server stays local over stdio, where the SDK applies no token check, so its credential comes from its environment.
- **008:** Anthropic generates text; an open-source embedding model runs on our own infrastructure (owner's choice, 2026-12-28). Phase 2 compares multilingual models on real recipes to pick the exact one, and sets the Anthropic budget. Until then only fakes run.
- **011:** saffron is a fill, never text; a darker border outlines controls.
- **012, 013:** administrator approval before publication and closed registration until F17 is delivered; saved exclusions move to Phase 2.
- **Versions:** TypeScript 6.0 and ESLint 9, because typescript-eslint stops below TypeScript 6.1 and eslint-plugin-jsx-a11y stops at ESLint 9. Review when both support newer releases.

## Implementation choices confirmed at the Phase 0 gate

- **018:** CSS Modules instead of Tailwind.
- **019:** synchronous domain code (SQLAlchemy sessions, FastAPI thread pool), because Celery tasks are synchronous and both processes share the same services.
- **020:** one browser origin: the web server forwards API paths, so session cookies need no cross-origin rules.
- **021:** an email catcher runs locally from Phase 1, because F01 verifies addresses.
- **022:** ESLint 9 no longer receives support. It stays only until eslint-plugin-jsx-a11y accepts ESLint 10.
- **023:** Python tests, linters and type checks run in Docker, never in a local virtual environment. Windows application control blocks unsigned interpreters, and every computer gets the same result.
- **024:** npm `overrides` force patched versions of three packages used by the client generator (cross-spawn, js-yaml, semver). Remove them once `@hey-api/openapi-ts` updates its own.

## Phase 1 choices approved on 2026-12-28

Details and reasons are in the [Phase 1 plan](delivery/PHASE-1-PLAN.md).

- **025:** uploads go through the API and images are served from the site's own address.
- **026:** SeaweedFS in single-container `mini` mode, telemetry off.
- **027:** Mailpit as the local email catcher.
- **028:** closed registration through single-use invitation links.
- **029:** search with PostgreSQL full text, trigrams and `unaccent`.
- **030:** atlas drawn as SVG from Natural Earth shapes, beside an equivalent list.
- **Terms:** cuisines, regions and specialties share one table, `terms`, with a kind. They are stored, searched and linked in the same way, and the API still has one address for each.
- **Close spellings:** the search only uses them when no recipe has the exact words, and the page says so. Otherwise "soup" would also bring "sour cream".
- **Quantities:** the page scales them, not the AI. Weights and volumes are rounded as a kitchen scale reads, spoons and pieces use fractions, and a line without a quantity never changes. Cooking times are never scaled, and the page says so.
- **Timers:** a timer stores when it ends, not how many seconds went by, because browsers slow down hidden pages. Timers live in the tab (`sessionStorage`) and survive a reload. A closed tab cannot ring.
- **Samples:** `backend/app/samples` holds recipes written by an AI for development and tests. They carry that label, and the command that loads them refuses production.
- **Forms:** the account forms use native validation and the errors of the API, so React Hook Form and Zod wait for the recipe editor (slice 6), whose lists need them.
- **Corpus:** twelve countries from the Wikibooks Cookbook (CC BY-SA 4.0), plus the owner's own recipes.

## Mandate of 2026-12-28

The owner lifted the phase gates and asked for the whole project to be built, with the Anthropic key added at the end. Choices made since then are listed in [CHOICES](delivery/CHOICES.md) and wait for the owner's final review.

- **032:** `cryptography` encrypts the secrets of the second factor, with the key `APP_SECRET_KEY`. The codes themselves need the standard library only.
- **033:** `qrcode.react` draws the QR code in the page, so the secret never goes to another service.
- **034:** Caddy 2.11 in front of the production site, for certificates and HTTPS.

## Search by meaning (Phase 2)

- **031:** the embedding model is `intfloat/multilingual-e5-small` (MIT, 384 dimensions), served by Text Embeddings Inference 1.10 in its own container. Measured on 2026-12-28 with `python -m app.manage evaluate-search`: 70 questions over 73 recipes.

| Search | Recall@5 | Found, of 62 | In other languages, of 10 |
|---|---|---|---|
| Words only | 67% | 44 | 3 |
| Words and paraphrase-multilingual-MiniLM-L12-v2, equal parts | 84% | 54 | 8 |
| Words and multilingual-e5-small, equal parts | 89% | 57 | 9 |
| Words (0.2) and multilingual-e5-small (1), kept | 95% | 60 | 10 |

A third model, granite-embedding-107m-multilingual, does not run in this server. The target was 85%. The figures are optimistic: an AI wrote the questions knowing the recipes, the same questions chose the weight, and 73 recipes are few. Measure again when the catalog grows. A question about something else is recognized (3 of 3), but a dish that the atlas does not have (5 questions) still brings its neighbors, so an answer must say that they are neighbors.

## Ten more features (2026-12-29)

The owner asked for ten more features, a basket with a PDF, classics of nearly every country, photos and a livelier site. Details: [CHOICES, second part](delivery/CHOICES-2.md).

- **ReportLab** draws the PDF on the server. It is the one new library, BSD licensed, and needs no browser.
- **Wikipedia** joins Wikibooks and Wikimedia Commons in the list of addresses that the worker may read, only to find the photo of an article.
- **The basket stays in the browser.** The server computes and forgets, so no table and no account are needed.
- **Approval of many recipes at once** carries the version of each one that was on the screen. A recipe that changed meanwhile stays in the queue.

## Estimates in place of "Not given" (2026-12-29)

The owner does not want to read "Not given" on a recipe. The AI estimates the missing servings, time and difficulty, and the page says so. This replaces the earlier rule that an unknown value is never guessed. Allergens keep that rule: a food that nobody checked is never shown as safe.

## Finding a recipe (2026-12-29)

The owner found `/recipes` hard to read and asked for filters such as quick and slow, as other cooking sites have.

- **A new optional fact, the kind of dish** (`course`), one of nine. The writer chooses it, or the AI estimates it like the other facts.
- **Filters in the words of a cook:** quick, within the hour, slow, little work, short list, no meat or fish. Each one counts at once and lives in the address.
- **"No meat or fish" reads the food list.** It is a help to choose, not a promise about a diet, and the page says so.
- The API only gained optional parameters and one field, so older clients keep working.

## Programs and the little wonders (2026-12-29)

- **Asked by the owner:** every feature is also a tool of the MCP server.
- **Two new token scopes**, `kitchen:read` and `kitchen:write`, chosen one by one on the page of the tokens. Older tokens do not have them. They open only the routes that use `KitchenReader` and `KitchenWriter` in [token_access.py](../backend/app/api/v1/token_access.py).
- **Refused:** one scope for everything (a program that reads would also write), and tools that delete or send.
- **Private links** hold their secret after the `#`, and the API receives it in a header. An address with the secret would stay in logs.

## Programs and the household (2026-12-29)

- **Asked by the owner:** every feature is also a tool of the MCP server, so the earlier ones joined it: pantry, meals, lists, journal, passport, favorites, suggestions, table, timeline, cousins, basket, told recipe and rescue.
- **Two more scopes**, `household:read` and `household:write`. `kitchen:read` was not widened: a token made for the little wonders would have opened a pantry without anyone agreeing.
- **What a program adds, it can also see.** The API answers a new food with the whole pantry. The page of the tokens says so.
- **A basket hides the pantry from programs.** `recipe:read` opens `/basket`, so only a session takes away what is at home.
- **Refused:** changing or deleting, setting the exclusions, and anything that speaks to other people.

## Prices of a shop (2026-12-29)

- **Asked by the owner:** the person chooses a shop in the basket and sees approximate prices, found online over MCP or by the AI of the site.
- **The program of the person searches first.** The MCP server opens no page: the program uses its own search and writes what it read, with the address. It costs the site nothing.
- **The model of the site can search too,** with the web search of the same provider, inside the same daily budget and open to the same people as the other AI features.
- **The shops belong to the household,** so `household:read` and `household:write` open them, for tokens that already have these scopes too. The page of the tokens says so.
- **Refused:** reading the sites of the shops with our own code (their rules, and fragile), and a price without a source from a program or a model.

## The kitchen of every day (2026-12-29)

The owner asked for F48 to F57 without a stop, which covers these decisions:

- **People of one home read and change each other's pantry, meals and lists.** Each row keeps its owner; the right comes from living together, checked on every request by [sharing.py](../backend/app/modules/homes/sharing.py). A program with a token of one person therefore sees the shared rows too, and the page of the tokens says so.
- **A token with `household:write` may tick or correct a line of a list.** It still deletes nothing.
- **The browser keeps recipes and lists for later,** erased at sign-out. The content policy now allows the manifest and the worker of the site itself.
- Details and limits: [CHOICES-4](delivery/CHOICES-4.md).

## Clean boundaries and one design system (2026-12-30)

The owner asked for a clean architecture, a design system without a flaw and a new design of what was ugly or hard to understand. The [plan](delivery/PLAN-CLEAN-DESIGN.md) holds the audit. Nothing changed in the API, the data or the permissions.

- **Imports go one way,** in the backend and in the frontend, and a test on each side fails when one does not ([SYSTEM](architecture/SYSTEM.md#direction-of-the-imports)). What reads every module now lives in `app/sitewide`.
- **Shared looks belong to components,** in a cascade layer, instead of being written again in 54 style sheets ([DESIGN](product/DESIGN.md#components)).
- **Each page loads alone.** The offline pages are fetched after the first one, because the worker of the pocket only keeps files that were loaded.
- **The design world stays:** colors, drawings, plates, atlas and motion. The layout, the menu and the kitchen changed.
- **No new library** and no CSS framework (ADR 018 stands). Fraunces, already installed, supplies the letters that Caprasimo lacks.

## License (2026-12-29)

The owner chose the [MIT license](../LICENSE) for the project. Imported recipes, photos, fonts and libraries keep their own: see [RIGHTS](product/RIGHTS.md).

## Owner decisions still needed

- (Before launch) Product/brand name and final visual identity.
- (To turn the AI on) Anthropic key and budget.
- (Before launch) Opening of registration, production region and hosting, mail service.
- (Before launch) Reading of the privacy and rules pages by someone who knows the law, name of the publisher.
- (Final review) The messaging policy and the other details in [CHOICES](delivery/CHOICES.md), which were decided alone.

## ADR template

ID, date, status, context, decision, alternatives, consequences, approval, validation evidence. Do not mark accepted until the owner actually approves the material choice.
