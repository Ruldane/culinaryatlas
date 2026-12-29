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
| set_table | Dishes for guests who do not eat the same things (F34) | recipe:read |
| plan_timeline | The steps of several dishes, ready together (F35) | recipe:read |
| find_cousins | Dishes of other countries with the same main foods (F36) | recipe:read |
| fill_basket | What to buy for some recipes, by aisle, without looking at the pantry | recipe:read |
| rescue_dish | Ask how to save a dish that goes wrong (F31) | assistant:run |
| tell_family_recipe | Put a recipe that someone tells in order (F30) | assistant:run |
| get_kitchen_help | The answer to one of these two | assistant:run |
| keep_family_recipe | Keep a told recipe as a private draft | household:write |
| get_pantry, add_to_pantry | What is at home (F18) | household:read, household:write |
| plan_against_waste, find_next_buys | Dinners around what expires, and the food that opens the most recipes (F32, F33) | household:read |
| get_meal_plan, plan_meal | The meals of the week (F19) | household:read, household:write |
| list_shopping_lists, get_shopping_list, keep_shopping_list | The shopping lists (F19) | household:read, household:write |
| tick_shopping_item | Ticks a line, or takes the tick back; the whole home sees it (F51) | household:write |
| get_home | Who shares the kitchen (F48). Joining and leaving stay on the site | household:read |
| list_dinner_votes, start_dinner_vote, vote_for_dinner | The vote of the evening (F49) | household:read, household:write |
| get_reminders | What to soak, thaw or marinate the evening before (F50) | household:read |
| read_cooking_journal, write_in_journal | What was cooked, and how it went (F27) | household:read, household:write |
| list_shops, add_shop | The shops of the person (F47) | household:read, household:write |
| estimate_basket | What some recipes cost in a shop, roughly, and the foods without a price (F47) | household:read |
| note_shop_prices | Writes prices that the program read online, each with its page (F47) | household:write |
| search_shop_prices, get_price_search | The model of the site searches instead, for a program that cannot (F47) | assistant:run |
| keep_receipt | Puts the food of a receipt in the pantry with what it cost; the program reads the photo itself (F52) | household:write |
| cost_dish | What a dish and one plate of it cost in a shop, and the foods without a price (F53) | household:read |
| plan_batch | Spreads one cooking over the free days, with what is frozen; plans nothing (F54) | household:read |
| keep_batch | Puts these meals in the week, once the person agreed (F54) | household:write |
| share_with_child | Who does each step of a recipe, by age of the child, and why (F55) | recipe:read |
| list_gestures | The gestures that the site explains (F56) | recipe:read |
| explain_gesture | One gesture: three movements and the mistake to avoid (F56) | recipe:read |
| get_family_book | The family book, and recipes that could go in it (F57) | household:read |
| add_to_family_book | Add recipes at the end. Nothing is removed, and the person prints it on the site (F57) | household:write |
| get_passport | The countries cooked so far (F28) | household:read |
| list_favorites, keep_recipe | The favorites (F07) | household:read, household:write |
| get_suggestions | Recipes to discover, each with its reason (F25) | household:read |

Resources: `culinary://recipes/{slug}` and `culinary://cuisines`, with the scope recipe:read.

The household has its own two permissions, because it says more about a person than a recipe does. Each one is ticked on the page of the tokens, and an older token never gains them ([decision](../DECISIONS.md#programs-and-the-household-2026-12-29)). A program that may add also sees what it added to: `add_to_pantry` answers with the whole pantry.

What stays on the site, on purpose or because it needs a screen:

| Not a tool | Why |
|---|---|
| Comments, follows, messages, reports (F13 to F17) | They speak to other people in the name of the person |
| Publishing a recipe, photos (F05, F06), account, exclusions, imports, administration | They need the person, and exclusions protect them |
| The voice of a capsule, reading aloud, photos of a card or a pantry (F22, F24, F29, F46) | They need a microphone, a speaker or a camera |
| Translation (F23) | The program already speaks the language of the person |
| Collections (F07), PDF pages | Not built as tools |

A tool that gives a private link gives it to the person: no tool sends anything. Nothing deletes either: that stays on the site.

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

- [test_offer.py](../../mcp/tests/test_offer.py): the exact list of tools, and the choices compared with the contract of the API.
- [test_server.py](../../mcp/tests/test_server.py): missing or refused token, missing scope, unknown recipe, invalid arguments, busy, too many calls, API down or slow, answer too long, and no secret in errors or logs.
- [test_tools.py](../../mcp/tests/test_tools.py): what each tool sends and returns, links, credits, safety notes and resources.
- [test_api_tokens.py](../../backend/tests/features/accounts/test_api_tokens.py): scopes, expiry, revocation, limits, and the routes that a token does not open.
- [test_household_tokens.py](../../backend/tests/features/accounts/test_household_tokens.py): what a program reads and adds at home, that it ticks a line but deletes nothing, and that a basket never shows it the pantry.
- [test_shops.py](../../mcp/tests/test_shops.py): a price needs its page, and what an estimate says.
- [test_receipts.py](../../mcp/tests/test_receipts.py): a confirmed receipt, and the cost of a plate.
- [test_batches.py](../../mcp/tests/test_batches.py): one cooking for several meals.
- [test_lessons.py](../../mcp/tests/test_lessons.py): the gestures, and a recipe shared with a child.
- [test_books.py](../../mcp/tests/test_books.py): the family book, read and filled.
- [test_homes.py](../../mcp/tests/test_homes.py): the home without private details, and votes that hide the score.
- [mcp.spec.ts](../../frontend/tests/e2e/mcp.spec.ts): a token created in the browser, a real client over stdio, an adaptation with the fake model, nothing published, then the token revoked.
