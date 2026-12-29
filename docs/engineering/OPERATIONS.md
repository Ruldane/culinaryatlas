# Running the site for real people

For the person who operates the server. Everything here was rehearsed on a developer's computer with `python scripts/rehearse_production.py`, never on a real server or a real domain.

## What is needed

- One Linux server with Docker and Compose 2.30 or later, 4 GB of memory and 40 GB of disk. The size is an estimate: only a developer's computer was measured.
- Python 3.12 or later on the server, for the scripts.
- A domain name that points to the server, with ports 80 and 443 open and nothing else except SSH.
- An account at a mail service, with SPF, DKIM and DMARC set for the domain.
- A second place, outside the server, for the backups and the secrets.

Choosing and paying the host, the domain and the mail service belongs to the owner.

## How it is built

| Part | Reached from | Talks to the outside |
|---|---|---|
| Caddy: certificates, HTTPS, size of requests | the internet, 80 and 443 | certificate authority |
| nginx: pages of the site | Caddy | no |
| API | Caddy | no |
| Worker | nobody | mail server, Anthropic, Wikibooks |
| PostgreSQL, Redis, photos | API and worker | no |
| Model for the search by meaning | API and worker | yes, for the first download |

Caddy replaces the address that a visitor claims to have, so the limits by address hold. No request is written in the logs of the API: errors only, with an identifier.

## First start

1. Copy the repository to the server, at a tagged version.
2. `cp .env.production.example .env.production`, `chmod 600 .env.production`, then fill it. Each secret comes from `openssl rand -hex 32`. Copy the secrets to the second place.
3. `docker compose -f compose.production.yaml --env-file .env.production up -d --build --wait`
4. Invite yourself: `manage invite --administrator`, where `manage` stands for the line below.
5. Register, confirm the address, then turn the second factor on in **Account, Security**. Until then you act as a member.
6. Open `/admin/status`: it must show no problem.

```bash
docker compose -f compose.production.yaml --env-file .env.production exec -T api python -m app.manage status
```

| Command of `app.manage` | Use |
|---|---|
| `status` | the numbers of `/admin/status`; the exit code is 1 when something is wrong |
| `invite`, `invite --administrator` | print a link for one person |
| `reset-second-factor EMAIL` | someone lost the phone and the recovery codes: check who asks, outside the site |
| `list-erased`, `erase-account ID` | accounts that left; delete them again after a restore |
| `reindex` | compute the missing vectors of the search |

## Every day

Two lines of cron: the backup at night, and the state every ten minutes. Connect the second to whatever sends you an alert.

```bash
15 3 * * * cd /srv/atlas && python3 scripts/backup.py create
*/10 * * * * cd /srv/atlas && docker compose -f compose.production.yaml --env-file .env.production exec -T api python -m app.manage status || your-alert
```

Also watch from another place that `https://your-domain/ready` answers 200, and the free disk space.

## Backups

`backup.py create` writes `backups/DATE/`: the database, the photos, the voices of the capsules and their sums. Backups older than 30 days are deleted, except the last three. Copy each one to the second place, encrypted: it holds the messages and the addresses of real people. Photos of pantries and the queue of jobs are not saved.

To restore, on this server or a new one:

```bash
python3 scripts/backup.py restore backups/2026-12-28-031500 --yes
```

1. It checks the sums, and stops if a file is damaged.
2. It reads the numbers of the accounts that were deleted, if the current database still answers. Otherwise pass `--erased FILE`: the numbers are in the logs of the API (`Account ... is erased`).
3. It replaces the database and the photos, applies the migrations, deletes those accounts again, and starts the site.

What was written after the backup is lost: up to 24 hours with one backup each night. Rehearse a restore every three months, on another computer.

## A new version

1. On that version, run `check.py`, `check_browsers.py`, `check_security.py` and `rehearse_production.py`, all in `scripts/`.
2. On the server: `backup.py create`, take the new version, change `SITE_VERSION`, and run the start command again. The migrations run once, before the new API. The site is away for some seconds.
3. Look at `/admin/status` and open a recipe.

To go back: take the previous version and the previous `SITE_VERSION`, then start again. That is enough when the release has no new file in `backend/alembic/versions`. Otherwise restore the backup of step 2. Migrations are not undone on a live site: a correction is a new migration.

Once a month, even without a new version, run the same command with `build --pull --no-cache` instead of `up -d --build --wait`, then the start command. The images then receive the corrections of their systems.

## When something goes wrong

| Sign | First thing to do |
|---|---|
| The site does not answer | `docker compose ... ps`, then `logs --tail 100` of the part that is not healthy. The worker is unhealthy about two minutes after it loses the queue |
| `work_late`, `work_failed` | `logs worker`; the mail server is the usual reason |
| `ai_failing`, `ai_budget_spent` | the assistant searches without the model meanwhile; check the key and the budget |
| `vectors_missing` | `logs embeddings`, then `reindex` |
| A key or a password leaked | replace it at the provider and in `.env.production`, start again; for the database password, change it in PostgreSQL first |
| `APP_SECRET_KEY` leaked or lost | replace it, then `reset-second-factor` for each person who had one |
| Someone entered the server | stop Caddy, keep the logs, change every secret, restore on a new server. Personal data that leaked may have to be reported within 72 hours: ask a lawyer now, not then |

## Content that must go

Reports arrive at `/admin/moderation`. An administrator can hide a recipe, a comment or a message at once, with the reason that its author reads. For a claim about copyright: hide first, keep the message, answer the person, then decide. The rules for sources are in [SECURITY](SECURITY.md).
