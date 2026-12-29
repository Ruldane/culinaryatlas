# Culinary Atlas

An AI-first cookbook laid out like an atlas. "Culinary Atlas" is a working title. Everything runs on one computer; nothing is online yet. State of the work: [docs/PROGRESS.md](docs/PROGRESS.md).

## Start

You need Docker with Compose 2.30 or later.

```bash
cp .env.example .env    # then choose a POSTGRES_PASSWORD
docker compose up --build --wait
```

- Site: http://localhost:5180
- API: http://localhost:8010/docs
- Emails sent by the site: http://localhost:8025

Migrations run by themselves before the API starts, and add sample recipes that carry an AI label. Change the ports in `.env` if they are taken.

| Need | Command |
|---|---|
| Update containers as files change | `docker compose watch` |
| Invite yourself as administrator | `docker compose exec api python -m app.manage invite --administrator` |
| Invite a member | the same without `--administrator`, or the Invitations page |
| See what waits or failed | `docker compose exec api python -m app.manage status`, or `/admin/status` |
| Turn the assistant on | put `ANTHROPIC_API_KEY` in `.env`, then start again ([ASSISTANT](docs/ai/ASSISTANT.md)) |
| Read the logs | `docker compose logs -f api worker` |
| Stop, and keep the data | `docker compose down` |

## Check

You also need Node 24 and Python 3.13 or later. Python packages stay inside Docker.

```bash
npm ci --prefix frontend
npx --prefix frontend playwright install chromium
python scripts/check.py            # everything, in parallel
python scripts/check.py --no-e2e   # without the browser tests
docker compose -f compose.test.yaml --profile e2e down    # stop the test stack
```

One backend test, for example:

```bash
docker compose -f compose.test.yaml run --rm --no-deps backend-tools pytest tests/unit/test_config.py
```

After a change of the API, update the contract and the typed client:

```bash
docker compose -f compose.test.yaml run --rm --no-deps backend-tools python -m app.openapi_export
npm run api:generate --prefix frontend
```

Before a release, there is more: `check_browsers.py` for Firefox and Safari, `check_security.py` for secrets and known flaws, both in `scripts/`, and the [load measure](docs/engineering/PERFORMANCE.md).

## Put it online

Read the [launch report](docs/delivery/LAUNCH.md), then [OPERATIONS](docs/engineering/OPERATIONS.md). Before that, rehearse on your computer. The script starts the production site under another name, destroys it, restores it, and removes what it made:

```bash
python scripts/rehearse_production.py
```

## Find your way

| Folder | Content |
|---|---|
| [frontend/](frontend) | React application, and the nginx configuration that serves it |
| [backend/](backend) | FastAPI application and Celery worker, from one code base |
| [mcp/](mcp) | MCP server, a client of the API |
| [contracts/](contracts) | OpenAPI file shared by the backend and the frontend |
| [deploy/](deploy) | Configuration of the production door |
| [scripts/](scripts) | Checks, backups and the rehearsal |
| [docs/](docs) | Specification; start with [MASTER_PLAN.md](MASTER_PLAN.md) |

Rules for contributors and agents are in [AGENTS.md](AGENTS.md).
