# API contracts

All endpoints are under /api/v1 except health/readiness and generated documentation. FastAPI publishes OpenAPI. Validate request and response schemas, cap payload sizes and paginate lists.

## Conventions

- JSON success payloads contain typed data; errors contain stable error code, safe message and request ID.
- Use cursor pagination with stable ordering for large result sets and document filter semantics.
- Return 401 unauthenticated, 403 forbidden (or 404 to avoid resource disclosure), 409 conflict, 422 invalid payload, 429 rate limited.
- Enforce authenticated identity server-side; never trust a submitted user_id as the current actor.
- Cookie-based session authentication for browser, CSRF protection for state-changing requests, explicit scoped token mechanism for MCP.
- Every state-changing request must come from the site's own origin. Once signed in, it also carries the `X-CSRF-Token` header given by GET /auth/session and by POST /auth/login.
- Error codes are stable and listed in the texts of the interface as `problem.<code>`. The interface never shows the message of the server.
- For asynchronous processing, return 202 plus job ID and status URL.
- Use versioned schemas with backward-compatible evolution; regenerate typed client via OpenAPI.

## Endpoint proposal

| Feature | Endpoints |
|---|---|
| F01 (built) | POST /auth/register, /auth/login, /auth/logout, /auth/verify, /auth/verification, /auth/recover, /auth/reset; GET /auth/session; GET/PATCH /me; GET /profiles/{handle}; GET/POST /admin/invitations |
| F02 | GET /countries, /countries/{code}, /cuisines, /regions, /specialties |
| F03 | GET /recipes?query=&country=&term=&ingredient=&max_time=&min_time=&max_prep=&max_ingredients=&difficulty=&course=&without_group=&sort=&cursor=&limit=, GET /ingredients; `ingredient` can be repeated and all must be present; `without_group` can be repeated and leaves out the recipes with a food of that group; `sort=quickest` puts the unknown times last; an unknown fact never passes its filter; `approximate` says that only close spellings were found. With words, 240 requests a minute for each address |
| F04 | GET /recipes/{slug}; the browser scales the quantities, without AI |
| F05 | GET/POST /studio/recipes; GET/PATCH/DELETE /studio/recipes/{id}; GET /studio/recipes/{id}/preview; POST /studio/recipes/{id}/submit, /withdraw; GET /admin/reviews, /admin/reviews/{id}; POST /admin/reviews/{id}/approve, /return; GET /admin/recipes/hidden; POST /admin/recipes/{slug}/visibility. A save carries the `revision` it started from; a decision carries the `version_id` that was read |
| F06 | POST /media; GET /media/{id}; GET /media/{id}/{small, medium or large} |
| F07 | GET /me/favorites; PUT/DELETE /me/favorites/{slug}; GET/POST /me/collections; GET/PATCH/DELETE /me/collections/{id}; PUT/DELETE /me/collections/{id}/recipes/{slug}; GET /me/kept/{slug} says where one recipe is kept |
| F08 | GET/POST /admin/imports; the recipes then use the review, visibility and deletion endpoints of F05 |
| F10 (built) | GET /matches?have=&without_group=&without=&max_time=&limit=; `have`, `without_group` and `without` can be repeated. What a signed-in person saved as left out always applies. Each match lists what is there, missing, a staple, or not checked. 60 requests a minute for each address |
| F09, F11, F12 (built) | POST /assistant/runs (202, with an `Idempotency-Key`); GET /assistant/runs/{id}; POST /assistant/runs/{id}/cancel, /save; GET /assistant/threads; GET/DELETE /assistant/threads/{id}. With `recipe`, a run adapts that recipe. Read the run until its status is final |
| F13, F14 (built) | GET /profiles/{handle} with counts, /profiles/{handle}/relation; PUT/DELETE /profiles/{handle}/follow; GET /me/following, /me/feed; GET /recipes?cook={handle} |
| F15 (built) | GET/POST /recipes/{slug}/comments; PATCH/DELETE /comments/{id}; GET /recipes/{slug}/reactions; PUT/DELETE /recipes/{slug}/reactions/{loved or cooked} |
| F16 (built) | GET /conversations, /conversations/{handle}; POST /conversations/{handle}/messages (201, with an `Idempotency-Key`), /conversations/{handle}/read; GET/PATCH /me/community says who may write and which news are refused |
| F17 (built) | POST /reports; GET /me/blocks; PUT/DELETE /me/blocks/{handle}; GET /me/decisions; POST /me/decisions/{id}/appeal; GET /admin/moderation; PATCH /admin/reports/{id}, /admin/appeals/{id}; POST /admin/decisions/{id}/undo |
| F18 (built) | GET/POST /me/pantry/items (1 to 50 at once, the answer is the whole pantry); PATCH/DELETE /me/pantry/items/{id}; GET /me/pantry/matches |
| F19 (built) | GET /me/meal-plan?start&end (35 days at most); POST /me/meal-plan/entries; PATCH/DELETE /me/meal-plan/entries/{id}; GET/POST /me/shopping-lists; POST /me/shopping-lists/from-plan; GET/PATCH/DELETE /me/shopping-lists/{id}; POST /me/shopping-lists/{id}/put-away, /items; PATCH/DELETE /me/shopping-lists/{id}/items/{item_id} |
| F20 (built) | GET/PATCH /me/preferences; the fields left out of a change stay as they are |
| F21 (built) | GET /me/notifications, /me/notifications/unread; POST /me/notifications/read |
| F22 (built) | POST /assistant/ingredient-images (the photo is the body, 202); GET /assistant/ingredient-images/{id} until its status is final |
| F23 (built) | GET /recipes/{slug}/translations/{language}, public; POST the same address to ask for one (202) |
| F24 (built) | No route: the voice stays between the person and their browser |
| F27, F28 (built) | GET/POST /me/journal; PATCH/DELETE /me/journal/{id}; GET /me/passport |
| F29, F30, F31 (built) | POST /assistant/family-recipes (the photo is the body), /assistant/told-recipes, /assistant/rescues (202); GET /assistant/kitchen-help/{id} until its status is final; POST /assistant/kitchen-help/{id}/save makes a draft |
| F32, F33 (built) | GET /me/ideas/waste?start&days, /me/ideas/next-buys |
| F34, F35, F36 (built) | POST /ideas/table; GET /ideas/timeline?slug= (repeated); GET /recipes/{slug}/cousins; public |
| F37 (built) | GET/POST /me/dinners; GET/DELETE /me/dinners/{id}; POST /me/dinners/{id}/link, /move, /progress. With the header `X-Link-Secret`: GET /dinners/guest, POST /dinners/guest/progress |
| F38 (built) | GET/POST /me/postcards; DELETE /me/postcards/{id}. With the header `X-Link-Secret`: POST /postcards/open, /postcards/throw-away |
| F39 (built) | GET /time, /countries/{code}/time?year=, /recipes/{slug}/time; public |
| F40 (built) | POST /assistant/memories, /assistant/memories/{id}/answers (202); GET /assistant/memories/{id} until its status is final |
| F41 (built) | GET, POST and DELETE /me/journey; POST /me/journey/dinners, /me/journey/notebook (PDF) |
| F42 (built) | GET and POST /duels; POST /duels/{id}/vote; DELETE /duels/{id} |
| F43 (built) | GET /weather?temperature=&sky=&month=; public |
| F44 (built) | GET, POST /me/restaurants; POST /me/restaurants/{id}/link, /menu, /bills; DELETE /me/restaurants/{id}, /bookings/{id}; GET /restaurants/held, POST /restaurants/held/bookings with X-Link-Secret |
| F45 (built) | GET, POST /me/ghost; POST /me/ghost/clue, /guess, /give-up |
| F46 (built) | GET, POST /me/capsules; PUT, GET /me/capsules/{id}/voice; POST /me/capsules/{id}/link; DELETE /me/capsules/{id}; GET /capsules/held, /capsules/held/voice with X-Link-Secret |
| F47 (built) | GET, POST /me/shops; DELETE /me/shops/{id}; POST /me/shops/{id}/estimate, /prices; DELETE /me/shops/{id}/prices/{id}; POST /assistant/price-searches (202), GET /assistant/price-searches/{id}; `shop` in /basket/pdf |
| F48 (built) | GET, POST, PATCH, DELETE /me/home; POST, DELETE /me/home/link; DELETE /me/home/members/{handle}; GET /homes/held, POST /homes/held/join with X-Link-Secret |
| F49 (built) | GET, POST /me/home/votes; POST /me/home/votes/{id}/ballot; DELETE /me/home/votes/{id} |
| F50 (built) | GET /me/reminders?today=, GET /me/reminders/calendar?today=&language= (iCalendar); `frozen` on the items of the pantry |
| F51 (built) | No route of its own. A token with `household:write` may now tick or correct a line of a list, PATCH /me/shopping-lists/{id}/items/{id} |
| F52 (built) | POST /assistant/receipt-images (the photo is the body, 202), GET /assistant/receipt-images/{id}; POST /me/receipts keeps the confirmed lines |
| F53 (built) | GET /me/shops/{id}/plates/{slug}?servings= |
| F54 (built) | POST /me/meal-plan/batches/preview, POST /me/meal-plan/batches; DELETE /me/meal-plan/batches/{id}; `batch` on the meals of the plan |
| F55 (built) | GET /recipes/{slug}/little-chefs; public, and no age is sent |
| F56 (built) | GET /gestures?language=; public |
| F57 (built) | GET, PUT /me/book; POST /me/book/recipes, which only adds; POST /me/book/pdf, for a session only |
| Basket (built) | POST /basket answers the lines by aisle, POST /basket/pdf?today&language the same on paper; public, and nothing is stored. POST /me/shopping-lists/from-basket keeps it as a list |
| Review queue (built) | GET /admin/reviews?country= with a card and the count of each country; POST /admin/reviews/approve takes up to 200 recipes, each with the version that was shown, and answers those that changed meanwhile |
| Accounts, Phase 5 (built) | `code` in /auth/login: 401 `code_required` only after a right password. POST /me/second-factor (password, answers a secret), /me/second-factor/confirm (first code, answers 10 recovery codes), /me/second-factor/remove (password and code). GET /me/export; POST /me/delete (password, and a code when it is on) |
| Operation, Phase 5 (built) | GET /admin/status: numbers and codes of problems, never words of anybody |
| F26 (built) | GET/POST /me/tokens; DELETE /me/tokens/{id}. With `Authorization: Bearer`, a token opens the public catalog and /matches (`recipe:read`), POST /assistant/runs and GET /assistant/runs/{id} (`assistant:run`), and the routes of F37 to F46 under /me (`kitchen:read`, `kitchen:write`). `household:read` and `household:write` open the readings and the additions of pantry, meals, lists, journal, passport, favorites and suggestions, never a deletion, and no change except a line of a list (F51) and a vote (F49) |

Exact naming is provisional. Record final API contract in an ADR before publishing externally.

## Answers of the assistant

A run is `queued`, `running`, `succeeded`, `failed` or `canceled`. Only the checked result is ever returned, never a partial text. `answer.kind` is `recipes`, `recipe`, `question`, `nothing` or `declined`. `written_by` tells whether a model wrote any word, and `fallback` why it did not. `error` and `fallback` are codes that the interface explains. Details: [ASSISTANT](../ai/ASSISTANT.md).

## Access rules

| Resource | Rule |
|---|---|
| Public recipe | Published and not hidden or retracted |
| Draft | Owner/editor with explicitly granted permission |
| Collection/pantry/preferences | Owner by default |
| AI run | Requesting user, plus narrowly scoped admin troubleshooting policy |
| Conversation | Its two members only; every send checks the follow, the choice of the recipient, the accounts and the blocks |
| Report | Its administrators; a reported message is copied into the report, and the rest of the conversation stays closed |
| Admin ingestion/moderation | Administrators whose second factor is on (403 `second_factor_required` until then) |
| Media | Visibility inherited from asset/resource; signed private access where needed |

A follow is not blanket messaging permission. Check recipient preference (followers, closed, etc.), account status, valid relationship and blocks on every send. Do not rely on frontend visibility of the message button.

## Reliability

Use idempotency keys for message creation, ingestion requests, media completion, and expensive AI runs. Use bounded rate limits and return retry metadata. Avoid exposing provider errors and credentials. Use optimistic updates only when rollback is clear and tested.
