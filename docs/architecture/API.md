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
| F03 | GET /recipes?query=&country=&term=&ingredient=&max_time=&difficulty=&cursor=&limit=, GET /ingredients; `ingredient` can be repeated and all must be present; an unknown time never passes `max_time`; `approximate` says that only close spellings were found |
| F04 | GET /recipes/{slug}; the browser scales the quantities, without AI |
| F05 | GET/POST /studio/recipes; GET/PATCH/DELETE /studio/recipes/{id}; GET /studio/recipes/{id}/preview; POST /studio/recipes/{id}/submit, /withdraw; GET /admin/reviews, /admin/reviews/{id}; POST /admin/reviews/{id}/approve, /return; GET /admin/recipes/hidden; POST /admin/recipes/{slug}/visibility. A save carries the `revision` it started from; a decision carries the `version_id` that was read |
| F06 | POST /media; GET /media/{id}; GET /media/{id}/{small, medium or large} |
| F07 | GET /me/favorites; PUT/DELETE /me/favorites/{slug}; GET/POST /me/collections; GET/PATCH/DELETE /me/collections/{id}; PUT/DELETE /me/collections/{id}/recipes/{slug}; GET /me/kept/{slug} says where one recipe is kept |
| F08 | GET/POST /admin/imports; the recipes then use the review, visibility and deletion endpoints of F05 |
| F10 (built) | GET /matches?have=&without_group=&without=&max_time=&limit=; `have`, `without_group` and `without` can be repeated. What a signed-in person saved as left out always applies. Each match lists what is there, missing, a staple, or not checked |
| F09–12 | POST /assistant/runs; GET /assistant/runs/{id}; GET /assistant/runs/{id}/events; POST /assistant/runs/{id}/cancel |
| F13–14 | PUT/DELETE /profiles/{handle}/follow; GET /me/feed |
| F15 | GET/POST /recipes/{id}/comments; PATCH/DELETE /comments/{id}; PUT/DELETE reactions |
| F16 | POST /conversations; GET /conversations; GET/POST /conversations/{id}/messages; POST read-state |
| F17 | POST /reports; PUT/DELETE /me/blocks/{id}; GET/PATCH /admin/reports/{id} |
| F18 | CRUD /me/pantry/items |
| F19 | CRUD /me/meal-plans; POST /me/shopping-lists/from-plan; CRUD shopping items |
| F20 (first part built) | GET/PATCH /me/preferences; the fields left out of a change stay as they are |
| F21 | GET /me/notifications; PATCH read-state/preferences |
| F22–24 | POST /assistant/ingredient-images; POST translation and voice job endpoints when implemented |
| F26 | Scoped MCP tools call existing authorized APIs or approved internal interfaces |

Exact naming is provisional. Record final API contract in an ADR before publishing externally.

## AI request and response shape (conceptual)

Request: prompt, optional intent, locale, servings, available ingredients, exclusions, appliances, maximum time, reference recipe ID, optional conversation/run ID.

Result: request ID, status, intent, structured candidate recipes, missing ingredients, source references, generated draft if applicable, warnings, clarification question, retrieval confidence metadata, provider usage when permitted by role.

SSE events (or polling fallback): queued, started, retrieval_complete, response_delta, validated_result, error, canceled. Use authenticated access and reconnect rules. The validated final object is authoritative; streamed partial text must not be interpreted as a complete recipe.

## Access rules

| Resource | Rule |
|---|---|
| Public recipe | Published and not hidden or retracted |
| Draft | Owner/editor with explicitly granted permission |
| Collection/pantry/preferences | Owner by default |
| AI run | Requesting user, plus narrowly scoped admin troubleshooting policy |
| Conversation | Members only; send requires active follow/recipient policy and no block |
| Admin ingestion/moderation | Explicit administrator/moderator roles |
| Media | Visibility inherited from asset/resource; signed private access where needed |

A follow is not blanket messaging permission. Check recipient preference (followers, closed, etc.), account status, valid relationship and blocks on every send. Do not rely on frontend visibility of the message button.

## Reliability

Use idempotency keys for message creation, ingestion requests, media completion, and expensive AI runs. Use bounded rate limits and return retry metadata. Avoid exposing provider errors and credentials. Use optimistic updates only when rollback is clear and tested.
