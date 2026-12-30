# System architecture

## Proposed baseline

| Area | Technology |
|---|---|
| Frontend | React, TypeScript, Vite, React Router |
| Server state/forms | TanStack Query, React Hook Form (the server validates, ADR 018) |
| UI/motion | CSS design tokens and CSS Modules (ADR 018), accessible primitives, Motion when a feature needs it |
| Backend | FastAPI, Python, Pydantic, SQLAlchemy 2, Alembic |
| Database | PostgreSQL, pgvector, full-text search, trigram indexes |
| Background jobs | Celery + Redis (queue and cache namespaces separated) |
| Media | S3-compatible storage, SeaweedFS locally (from Phase 1, ADR 005) |
| AI | Typed provider interfaces, Anthropic for generation, self-hosted open-source embedding model (ADR 008) |
| MCP | Python MCP SDK, separate entry point and transport |
| Test | pytest, HTTPX, React Testing Library, Vitest, MSW, Playwright, axe |
| Quality | Ruff, mypy or Pyright, ESLint, TypeScript checks, Prettier, line-size check |
| Runtime | Docker Compose, optional local object storage/email service profiles |
| CI | Git-hosted CI; build, checks, integration and E2E jobs |

Pin compatible versions and commit lockfiles after verifying the chosen libraries. Avoid requiring a paid search/automation/vector/database service. AI provider credentials are optional for offline development; real-provider evaluation requires configured credentials.

## Architecture approach

Modular monolith first: one backend application with cohesive feature modules, independently running API and worker processes sharing the same application code. Extract services later only when evidence warrants it. Frontend and MCP have independent builds/entry points.

Use dependency inversion at meaningful boundaries (repository, model provider, storage, clock, queue), not a framework for every function.

## Proposed repository tree

```text
/
├── MASTER_PLAN.md
├── AGENTS.md
├── CLAUDE.md
├── README.md
├── .env.example
├── .gitignore
├── compose.yaml
├── .mcp.json                   # local developer MCP only, no secrets
├── frontend/
│   ├── package.json
│   ├── package-lock.json       # or one approved alternative lockfile
│   ├── Dockerfile
│   ├── src/
│   │   ├── app/               # router, root providers, composition
│   │   ├── pages/             # route-level composition
│   │   ├── features/
│   │   │   ├── auth/
│   │   │   ├── recipes/
│   │   │   ├── discovery/
│   │   │   ├── assistant/
│   │   │   ├── creator/
│   │   │   ├── community/
│   │   │   ├── messaging/
│   │   │   ├── pantry/
│   │   │   └── meal-planning/
│   │   ├── components/ui/    # shared visual primitives
│   │   ├── lib/api/           # shared typed transport
│   │   ├── styles/
│   │   ├── i18n/
│   │   └── test/
│   ├── tests/e2e/
│   └── playwright.config.ts
├── backend/
│   ├── pyproject.toml
│   ├── uv.lock                # if uv selected
│   ├── Dockerfile
│   ├── alembic/
│   ├── app/
│   │   ├── main.py
│   │   ├── api/v1/            # router aggregation and shared dependencies
│   │   ├── registry.py        # the list of every module, for the migrations and the API
│   │   ├── core/              # config, errors, logging, auth dependencies
│   │   ├── modules/
│   │   │   ├── accounts/
│   │   │   ├── recipes/
│   │   │   ├── catalog/
│   │   │   ├── media/
│   │   │   ├── ingestion/
│   │   │   ├── social/
│   │   │   ├── messaging/
│   │   │   ├── moderation/
│   │   │   ├── pantry/
│   │   │   └── meal_planning/
│   │   ├── ai/
│   │   │   ├── runs/          # state, budget and model of one run
│   │   │   ├── orchestration/
│   │   │   ├── agents/
│   │   │   ├── retrieval/
│   │   │   ├── providers/
│   │   │   ├── prompts/
│   │   │   ├── schemas/
│   │   │   └── evaluation/
│   │   ├── sitewide/          # privacy, family book, state of the site: they read every module
│   │   ├── infrastructure/    # shared adapters, DB, cache, storage
│   │   └── worker/            # Celery entry, tasks and job wiring
│   └── tests/
│       ├── unit/
│       ├── integration/
│       ├── api/
│       └── ai_evals/
├── mcp/
│   ├── pyproject.toml
│   ├── Dockerfile
│   ├── src/culinary_mcp/
│   └── tests/
├── infra/                     # reverse proxy, compose overrides, CI helpers
├── scripts/                   # setup, seed, lint, test, file size
└── docs/
```

Create modules only when their phase needs them; avoid empty speculative boilerplate. Each feature can own components/hooks/api/types/tests in frontend and routes/schemas/service/repository/models in backend as appropriate. Split larger modules by use case.

## Direction of the imports

A file imports from the left, never from the right, and two neighbors never import each other in a circle.

- Backend: `core` < `infrastructure` < `modules` < `ai` < `sitewide` < `api`, `worker`, `commands`. Guard: [test_architecture.py](../../backend/tests/unit/test_architecture.py).
- Frontend: `lib` < `i18n` < `components` < `features` < `pages` < `app`. A page never borrows the style sheet of another folder. Guard: [boundaries.test.ts](../../frontend/src/app/boundaries.test.ts).

Each page of the site is its own file, loaded when someone opens it ([routes](../../frontend/src/app/routes/index.tsx)). The pages that must open without network are fetched in the background after the first one ([offline.ts](../../frontend/src/app/routes/offline.ts)).

## Execution model (ADR 004)

- Domain code and SQLAlchemy sessions are synchronous. FastAPI runs those handlers in its thread pool and Celery runs the same services, so one implementation serves both processes.
- Long work, including every assistant run, executes in the worker. The API stores the run, returns 202 and relays recorded events to the browser, so a dropped connection loses nothing.
- Work that must follow a database change is written to the `outbox` table in the same transaction, then dispatched to Celery.
- The browser sees one origin. The web server forwards API paths to FastAPI, so the session cookie needs no cross-origin rules.

## Example request flow

Browser submits “I have bacon and eggs” → typed HTTP endpoint → authenticate/validate/rate-limit → normalized request → intent router → deterministic filters + RAG retrieval → recipe candidates → optional LLM response → schema and citation validation → streamed progress / final typed result.

For source ingestion, media processing and embedding generation: request → persisted job record → queue/outbox dispatch → worker stages → commit revision/index → result status. Never hold a long database transaction across model/network calls.

## Boundaries and contracts

- Frontend must not connect directly to PostgreSQL, Redis, media admin API or AI provider.
- Backend features expose application services; cross-module writes go through the owning module.
- Use DB constraints plus service-level validation for ownership and business invariants.
- Use OpenAPI-generated frontend types in a documented generated path; regenerate and check contract drift in CI.
- Use provider-neutral domain schemas, with vendor-specific credentials/options kept in adapters.
- API processes are stateless except durable session data; workers retry idempotent jobs.
- Integration calls use bounded timeouts, retries with backoff and correlation IDs.

## Scaling path

Start with one database + one vector index strategy and a modest Redis-backed queue. Measure query latency, worker backlog, image bandwidth and provider cost. Add replicas, index partitioning, background worker pools or CDN only when justified. Privacy and data scoping must remain intact when caching/scaling.
