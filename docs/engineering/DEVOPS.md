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

`.env.example` (development) and `.env.production.example` list every key with a comment. `backend/app/core/config.py` checks them at startup, and refuses in production: plain HTTP, email without encryption, a short `APP_SECRET_KEY`, fake providers, looser limits, or administrators without a second factor.

Frontend receives only public configuration. No model keys exposed through Vite environment variables. Provider choice and model settings can be configured through backend settings; future admin UI may manage non-secret options but secret changes require privileged handling.

## Required developer commands

The README lists the exact commands. Migrations are a startup dependency: `docker compose up --build --wait` applies them before the API and the worker start, so there is no separate migration command. `python scripts/check.py` runs every check.

| File | Role |
|---|---|
| compose.yaml | Development stack, with named volumes and hot reload through `docker compose watch` |
| compose.production.yaml | The site for real people: [OPERATIONS](OPERATIONS.md) |
| compose.rehearsal.yaml | A mail server for `scripts/rehearse_production.py`, which starts the production stack here, destroys it and restores it |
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
9. On release, start the workflow `release.yml` by hand: every browser, and the rehearsal of production. The AI evaluation needs the key, so the owner runs it.

Use separate CI jobs with caches where helpful, explicit timeouts and job logs. Fake AI is default for CI. Real-provider runs require explicitly scoped secrets, budgets and controlled input.

## Known flaws

`python scripts/check_security.py` reads every commit for secrets, builds the four production images from fresh bases, and fails when a serious flaw has a correction that we did not take. A flaw without a correction is counted, not hidden. `ACCEPTED` in the script takes an exception with its reason; it is empty.

- The images take the corrections of Alpine at build time. The site is served by the official nginx image, because the one without root waits for weeks after a security release.
- Caddy is compiled in `deploy/Dockerfile` with the corrected Go and libraries. Go back to the plain image when the script accepts it.
- `.gitleaksignore` names one invented key of a test.

On 2026-12-29: no secret, and nothing late in the images. Without a correction yet:

- Pillow 13.0.0, GHSA-rr9w-vmjp-9cg9, moderate: a division in `ImageMath` can crash the program. The site never calls it, and refuses the TIFF files that it needs. The CI ignores this one by name.
- The two Python images count 2 critical and 65 high flaws in Debian packages. The two critical ones are in Perl (CVE-2026-151128 and CVE-2026-151129), which comes with Debian and which the site never runs. The high ones were counted, not studied one by one.

 PostgreSQL, Redis, SeaweedFS and the embedding model are not scanned: they are not published, and we do not build them.

## Observability and operations

As built: logs in JSON with a request identifier and never the words of people; `/admin/status` and `app.manage status` for the queue, failures, costs of the model and missing vectors. There are no traces and no history of measures: the monitoring of the host does that part.

Backups, restore, deployment, going back and incidents: [OPERATIONS](OPERATIONS.md).
