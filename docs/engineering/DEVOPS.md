# Docker, development and CI

## Local services

| Service | Purpose |
|---|---|
| frontend | Vite dev server or production static build served by reverse proxy |
| api | FastAPI application |
| worker | Celery worker using same backend image with distinct entry point |
| postgres | PostgreSQL with pgvector extension |
| redis | Jobs/cache (separate logical namespace or instance as appropriate) |
| media | SeaweedFS, S3-compatible local object store (from Phase 1) |
| migrate | One-shot migration service with controlled startup |
| mcp | Optional local controlled MCP server (profile) |
| mail | Local email catcher, required from Phase 1 because F01 verifies addresses |
| test-runner | Isolated E2E/CI execution profile if appropriate |

Only publish frontend/local API entry ports; keep database, cache and storage administration internal by default. Local developer overrides can expose explicitly selected ports. Use named volumes for persistent DB/media, healthchecks, dependency readiness, restart policies and pinned image versions. Do not assume service start order implies readiness.

## Docker build

- Independent frontend, backend and MCP Dockerfiles; multi-stage production builds where appropriate.
- Install dependencies from lockfiles, use dedicated non-root runtime users, minimal images and .dockerignore.
- Separate hot-reload dev overrides and production-like compose settings.
- Configuration validation at startup; no secret values in images or build args.
- API health endpoint for liveness, readiness endpoint for required DB/queue dependencies.
- Migrations must run via an explicit job; prevent multiple API replicas racing to migrate.
- Production uses reverse proxy, TLS, restricted internal networking, managed or approved self-hosted services.

## Environment configuration

.env.example contains documented, safe placeholders only. Separate compose defaults from secrets. Suggested keys:
- APP_ENV, APP_BASE_URL, LOG_LEVEL
- DATABASE_URL, REDIS_URL
- SESSION_SECRET, CSRF_SECRET, ALLOWED_ORIGINS
- STORAGE_URL, STORAGE_BUCKET, STORAGE_ACCESS_KEY, STORAGE_SECRET_KEY
- AI_PROVIDER, AI_MODEL, EMBEDDING_PROVIDER, EMBEDDING_MODEL, MODEL_BUDGET
- Provider API key(s), optional in mock mode
- MCP API endpoint and scoped credential (only when enabled)
- SMTP configuration when needed

Frontend receives only public configuration. No model keys exposed through Vite environment variables. Provider choice and model settings can be configured through backend settings; future admin UI may manage non-secret options but secret changes require privileged handling.

## Required developer commands

The README lists the exact commands. Migrations are a startup dependency: `docker compose up --build --wait` applies them before the API and the worker start, so there is no separate migration command. `python scripts/check.py` runs every check. A seed command arrives with the first recipes in Phase 1.

| File | Role |
|---|---|
| compose.yaml | Development stack, with named volumes and hot reload through `docker compose watch` |
| compose.test.yaml | Isolated stack for checks; its database lives in memory, so it cannot reach development data |

Ensure the first-start ordering works with migrations and healthchecks; if migration is a startup dependency, document the correct single command instead of requiring a redundant migration. Do not provide destructive volume-reset as routine setup. Add explicit test stack commands that cannot target production data.

## CI pipeline

1. Install pinned dependencies using lockfiles.
2. Run source/doc size checks, formatting, lint and type checks.
3. Run backend unit tests and frontend Vitest/Testing Library tests with coverage.
4. Start isolated services, apply migrations, run API/DB integration and MCP tests.
5. Regenerate OpenAPI client, verify contract drift.
6. Build Docker images and frontend.
7. Boot seeded stack, run Playwright; retain traces/screenshots/reports on failure.
8. Scan known dependency vulnerabilities, secrets and container images; handle findings explicitly.
9. On release, run full browser matrix, AI quality evaluation and accessibility/security checks.

Use separate CI jobs with caches where helpful, explicit timeouts and job logs. Fake AI is default for CI. Real-provider runs require explicitly scoped secrets, budgets and controlled input.

## Observability and operations

Structured logs with correlation/request/job IDs, traces around retrieval/model calls, counters for errors, token use, latency, queue depth, retries and ingestion stage. Provide a small administrator dashboard or documented metrics endpoint protected by role. Define baseline SLOs after measurement.

Database backups, media backup policy, restore test, migration rollback/forward strategy and deployment rollback. Protect production secrets and establish alerting and incident/takedown handling before launch.
