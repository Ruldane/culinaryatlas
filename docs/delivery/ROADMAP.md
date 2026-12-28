# Implementation roadmap and approval gates

Deliver vertical slices, not a finished frontend disconnected from backend. Each task includes implementation, automated tests, docs and demonstration.

## Phase 0 — Owner approval and scaffold

- Review product scope, original art direction, repository layout and stack.
- Resolve proposed decisions in docs/DECISIONS.md, especially auth, AI/embedding providers, MCP deployment and rights policy.
- Create React/TypeScript and FastAPI/Python apps in separate directories, worker/MCP project foundations.
- Configure Docker Compose, database migrations, test fixtures, CI, lint/type/format rules, file length checker and OpenAPI generation.
- Create AGENTS.md/CLAUDE.md and keep the modular docs tree. Configure developer Playwright MCP after reviewing official installation.
- Build initial original design tokens and a minimal home shell; no fake feature claims.

**Gate:** approved ADRs, reproducible Docker startup, health endpoints, migrations, frontend render, unit/component/integration/Playwright smoke tests and size checks green.

## Phase 1 — Recipe catalog and discovery

Features: F01–F08.

- Auth/profile and role model.
- Recipe domain/versioning, ingredients, taxonomy and original seed corpus.
- Home, world atlas, browse/filter/search, recipe details, portion scaling and cooking mode.
- Closed registration, and administrator approval before a recipe becomes public, until Phase 3 moderation exists.
- Local email catcher (needed by F01) and SeaweedFS media storage (needed by F06).
- Creator studio, media upload, drafts/publish, list/favorites/collections.
- Authorized ingestion staging, review, deduplication, source metadata, job status and retraction.
- Responsive and accessible screen designs; original/authorized imagery.

**Gate:** a new account can browse, save, create, publish and cook from a real persistent recipe. Ingestion authorization and takedown pass. Relevant feature tests and E2E pass.

## Phase 2 — RAG, AI assistant and MCP

Features: F09–F12, F26.

- Build versioned chunk/embedding pipeline, lexical/vector search, ranking, filters and citations.
- Bring forward the exclusions and allergens part of F20, so the assistant applies saved exclusions from its first release.
- Implement bounded intent router, recipe discovery and ingredient matching.
- Add validated original generation, substitutions, appliance adaptation and quality/safety checks.
- Assistant UI with streaming/status, no-match, explicit origin and save-as-draft action.
- Product MCP server with scoped tools and auth.
- Offline fixtures, evaluation corpus, real-provider benchmark with approved budget; record results and limitations.

**Gate:** catalog-backed query retrieves accessible evidence; “eggs and bacon” yields relevant matches or honest no-match; generation is clearly identified; adaptation does not mutate original; MCP cannot bypass permissions. Security and AI quality gates pass before enabling real AI for users.

## Phase 3 — Community

Features: F13–F17, F21.

- Creator profiles, follow relationships and personalized chronological feed.
- Comments, reactions and reports; moderation dashboard.
- Private messaging with recipient policy, follower requirement, blocking, inbox and notifications.
- Initially use reliable polling with cursor; add WebSocket/realtime only after measuring need and testing authorization/reconnect.
- Two-user/multi-context Playwright journeys and abuse/permission cases.

**Gate:** follower sends permitted message; stranger, opt-out or blocked sender cannot. Private content remains private. Report/moderation works with audit, feed excludes hidden content.

## Phase 4 — Household and advanced AI

Features: F18–F20, optionally F22–F25.

- Pantry, household preferences, meal plans, shopping lists and deterministic aggregation.
- Improved cooking companion and saved appliance preferences.
- Optional image recognition with confirmation, localization, voice and personalized recommendations as separate slices.
- Evaluate advanced capabilities independently; postpone any that fail quality or cannot be resourced.

**Gate:** household flow from pantry to suggested meals and shopping list works, private data is isolated, advanced features labeled and evaluated.

## Phase 5 — Release hardening

- Measure performance and cost; tune indexes, caches, queries, media and model budgets.
- Production deployment configuration, backup/restore test, monitoring, abuse controls, retention and deletion.
- Full browser/accessibility, security, migration, load and AI evaluation runs.
- Rights review for catalog and media, documentation for operators and creators.
- Release only approved features; no promises of untested worldwide coverage or real-provider reliability.

**Gate:** owner reviews launch readiness, risks, real test reports, deployment/rollback plan and known limitations.

## Slice report template

- Feature ID / objective and approved scope.
- Changed files/modules; rationale if architecture changed.
- Acceptance criteria and actual test commands/results.
- UX evidence (screenshots or Playwright trace where useful).
- Security/privacy/rights checks and AI quality results where applicable.
- Known issues, uncertainty, unexecuted tests and proposed next slice.
- Update docs/PROGRESS.md. Record decisions in docs/DECISIONS.md.

## Change management

If new requests modify feature scope or architecture, update the relevant document, acceptance test mapping and ADR before implementation. Do not rewrite completed phases or silently change their gates. Ask the owner when trade-offs materially affect cost, privacy, scope, stack or release.
