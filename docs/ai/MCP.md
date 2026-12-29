# Model Context Protocol (MCP)

There are two distinct requirements: a product MCP server exposing controlled culinary capabilities, and a developer MCP configuration for Claude's browser inspection. Neither replaces tests or the internal application API.

## Product MCP server (F26)

The server calls the API with the access token of one person. It holds no business rule and never reads the database. It runs over stdio only: an HTTP transport needs a threat model and the owner's approval first.

### Tools

| Tool | Purpose | Scope |
|---|---|---|
| get_service_status | Whether the platform runs | none |
| search_recipes | Words, ingredients, country, cuisine, time, pages | recipe:read |
| get_recipe | A public recipe with its origin and credits | recipe:read |
| list_cuisines | The cuisines that have recipes | recipe:read |
| match_ingredients | Recipes ranked by what is at hand | recipe:read |
| request_adaptation | Ask for a private new version; nothing is published | assistant:run |
| get_assistant_run | The checked answer of one's own request | assistant:run |
| list_shared_dinners, get_shared_dinner | Dinners of two distant kitchens (F37) | kitchen:read |
| plan_shared_dinner, move_shared_dinner | Plan one and get the link for the guest, or change its hour | kitchen:write |
| list_postcards | Postcards, and which ones were opened (F38) | kitchen:read |
| write_postcard | Write one and get its link | kitchen:write |
| travel_in_time | What a country could cook in a year, with sources (F39) | recipe:read |
| get_recipe_history | Which foods of a dish came from elsewhere, and when | recipe:read |
| find_lost_dish, answer_lost_dish | Look for the dish of a memory, round after round (F40) | assistant:run |
| get_lost_dish | The questions and the guesses of a round | assistant:run |
| get_world_journey | Where the person is, and what to cook next (F41); the notes stay on the site | kitchen:read |
| start_world_journey, cook_journey_stop | Leave, and write a dinner of the road in the journal | kitchen:write |
| list_duels | The duels, and whether the person can vote (F42) | kitchen:read |
| start_duel, vote_in_duel | Start one, or vote for the choice of the person | kitchen:write |
| cook_for_weather | What people cook under the same sky (F43) | recipe:read |
| open_restaurant | Opens a restaurant for one evening and gives its link (F44) | kitchen:write |
| list_restaurants | The restaurants of the person and the seats left, without the guests (F44) | kitchen:read |
| get_ghost_recipe | The recipe that waits for a name, its clues and the score (F45) | kitchen:read |
| meet_ghost_recipe | Starts the game with a first clue (F45) | kitchen:write |
| ask_ghost_clue | One more clue (F45) | kitchen:write |
| guess_ghost_recipe | Compares a name with the answer (F45) | kitchen:write |
| release_ghost_recipe | Gives up and reads the name (F45) | kitchen:write |
| seal_capsule | Closes the words of the person until a day and gives the link (F46) | kitchen:write |
| list_capsules | The capsules and their days, never what they say (F46) | kitchen:read |

Resources: `culinary://recipes/{slug}` and `culinary://cuisines`, with the scope recipe:read.

A future pantry tool requires separate consent, identity scoping and an ADR. A tool that gives a private link gives it to the person: no tool sends anything. Nothing deletes either: that stays on the site.

Private messages, administration, fetching of an address, shell, SQL and publication are never exposed.

### Set it up

1. Start the site: `docker compose up -d --wait`.
2. On the site, open Your account, then Access for other programs. Create a token with what the program needs. Copy it at once: it is shown one time.
3. Build the server: `docker compose --profile mcp build mcp`.
4. Add it to the client, with your own token in place of the example. Most clients read this format:

```json
{
  "mcpServers": {
    "culinary": {
      "command": "docker",
      "args": ["run", "--rm", "-i", "--network", "culinary_default",
               "-e", "CULINARY_API_URL=http://api:8000",
               "-e", "CULINARY_API_TOKEN", "culinary-mcp:local"],
      "env": { "CULINARY_API_TOKEN": "culinary_REPLACE_WITH_YOUR_TOKEN" }
    }
  }
}
```

Never commit a file that holds a real token. To stop a program, revoke its token on the same page: its next call is refused. A new password revokes them all.

## Identity and authorization

- MCP server authenticates and validates user/token scopes; actor context is passed to the backend without trusting model-supplied user IDs.
- The backend rechecks permissions on every call.
- As built: a token of 256 random bits, stored as a hash, valid 7, 30 or 90 days, 60 calls a minute. It opens the routes of [token_access.py](../../backend/app/api/v1/token_access.py) and nothing else.
- Local stdio uses explicitly configured scoped development credentials; do not accidentally reuse production credentials.
- No anonymous remote write tools. Bind development transport locally by default.
- Rate-limit expensive tool calls, validate schemas, cap output and timeouts.
- Report stable safe errors and correlation IDs; redact secrets from logs.
- Do not let untrusted returned content redefine tool instructions.

## Developer MCP for Claude

The project-local .mcp.json starts the version of `@playwright/mcp` pinned in frontend/package.json, with the installed Chrome, no window and a profile kept in memory. Its origin list limits mistakes; it is not a security boundary. Use it to inspect the local site, navigate, capture screenshots and reproduce UX problems. Require explicit permission before opening external or authenticated personal websites. Do not auto-enable arbitrary third-party servers or broad file/system access.

Use the actual versioned Playwright E2E suite under frontend/tests/e2e for reproducible assertions. MCP manual exploration alone is insufficient.

## Tests (F26)

- [test_server.py](../../mcp/tests/test_server.py): the exact list of tools, missing or refused token, missing scope, unknown recipe, invalid arguments, busy, too many calls, API down or slow, answer too long, no secret in errors or logs, and the choices compared with the contract of the API.
- [test_tools.py](../../mcp/tests/test_tools.py): what each tool sends and returns, links, credits, safety notes and resources.
- [test_api_tokens.py](../../backend/tests/features/accounts/test_api_tokens.py): scopes, expiry, revocation, limits, and the routes that a token does not open.
- [mcp.spec.ts](../../frontend/tests/e2e/mcp.spec.ts): a token created in the browser, a real client over stdio, an adaptation with the fake model, nothing published, then the token revoked.
