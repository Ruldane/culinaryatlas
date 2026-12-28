# Model Context Protocol (MCP)

There are two distinct requirements: a product MCP server exposing controlled culinary capabilities, and a developer MCP configuration for Claude's browser inspection. Neither replaces tests or the internal application API.

## Product MCP server (F26)

Build a small Python package in mcp/ with its own dependency manifest, tests, Dockerfile and entry point. Use a compatible official MCP SDK; verify transport/auth requirements against current official docs during Phase 0.

### Proposed structure

```text
mcp/
├── pyproject.toml
├── Dockerfile
├── src/culinary_mcp/
│   ├── server.py
│   ├── settings.py
│   ├── api_client.py
│   ├── auth.py
│   ├── tools/
│   │   ├── discovery.py
│   │   ├── recipes.py
│   │   └── assistant.py
│   ├── resources/
│   │   └── catalog.py
│   └── schemas.py
└── tests/
```

Start with local stdio for development and authenticated HTTP transport for approved remote clients only after threat modeling. The server calls the authoritative FastAPI application with scoped credentials; it does not duplicate business logic or query the database directly.

### Initial tools

| Tool | Purpose | Scope |
|---|---|---|
| search_recipes | Query, ingredients, cuisine, constraints, pagination | recipe:read |
| get_recipe | Read a published recipe/version and provenance | recipe:read |
| list_cuisines | Browse supported country/cuisine taxonomy | recipe:read |
| match_ingredients | Rank recipes based on explicit ingredients | recipe:read |
| request_adaptation | Return an authorized recipe adaptation draft, not publish | assistant:run |
| get_assistant_run | Return the requester's validated output/status | assistant:run |

Optional resource templates: public recipe by ID, cuisine taxonomy. Keep output bounded and structured, preserve origin/source fields. A future pantry tool requires separate consent, identity scoping and an ADR. Do not expose private messages, admin ingestion, arbitrary source fetch, shell, SQL or publication tools in the initial MCP.

## Identity and authorization

- MCP server authenticates and validates user/token scopes; actor context is passed to the backend without trusting model-supplied user IDs.
- The backend rechecks permissions on every call.
- Local stdio uses explicitly configured scoped development credentials; do not accidentally reuse production credentials.
- No anonymous remote write tools. Bind development transport locally by default.
- Rate-limit expensive tool calls, validate schemas, cap output and timeouts.
- Report stable safe errors and correlation IDs; redact secrets from logs.
- Do not let untrusted returned content redefine tool instructions.

## Developer MCP for Claude

Configure a project-local .mcp.json after checking the official Playwright MCP installation and pinning a version. Use it to inspect the local site, navigate, capture screenshots and reproduce UX problems. Require explicit permission before opening external or authenticated personal websites. Do not auto-enable arbitrary third-party servers or broad file/system access.

Use the actual versioned Playwright E2E suite under frontend/tests/e2e for reproducible assertions. MCP manual exploration alone is insufficient.

## Acceptance and tests (F26)

- Start MCP locally and discover expected tool schemas.
- Invoke search and recipe read against the seeded API; validate result shape and cited IDs.
- Exercise adaptation with fake AI provider and check no automatic publication.
- Check expired/missing token, insufficient scope, denied resource, private recipe and invalid args.
- Verify timeout, backend unavailable, output cap, rate limiting, and error redaction.
- Test explicitly that no shell/SQL/private-message/admin mutation tools are exposed.
- Provide setup guide with credential placeholders, Docker command and client configuration.
- Run MCP unit and integration tests in CI; optional client compatibility smoke test after SDK upgrades.
