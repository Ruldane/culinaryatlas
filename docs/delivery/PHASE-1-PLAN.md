# Phase 1 plan: recipe catalog and discovery

Status: approved by the owner on 2026-12-28, including the countries, the recipe source and choices 025 to 030. Slices 1 to 4 come first, then checkpoint A.

Goal: a person with an invitation can create an account, explore a small real catalog by country, cook from a recipe, save it, and publish their own after an administrator approves it. Features F01 to F08.

## Decisions approved by the owner

| # | Question | Proposal |
|---|---|---|
| 1 | First countries | Twelve, listed under "First corpus" |
| 2 | Recipe source | Wikibooks Cookbook, under CC BY-SA 4.0, plus the owner's own recipes |
| 3 | Technical choices 025 to 030 | Accept the table below |

## First corpus

Measured on Wikibooks on 2026-12-28, reading at most 50 recipes per country (68 for France). "Structured" means a separate ingredient list and numbered steps.

| Country | Read | Structured | With servings and time | With a photo |
|---|---|---|---|---|
| France | 68 | 67 | 18 | 20 |
| Italy | 50 | 49 | 21 | 10 |
| Spain | 23 | 23 | 11 | 13 |
| Turkey | 18 | 17 | 10 | 6 |
| Nigeria | 50 | 23 | 5 | 9 |
| Ethiopia | 37 | 36 | 1 | 3 |
| India | 50 | 49 | 17 | 20 |
| Thailand | 37 | 36 | 8 | 6 |
| Japan | 38 | 37 | 6 | 17 |
| Mexico | 50 | 50 | 12 | 14 |
| Brazil | 11 | 11 | 2 | 3 |
| Australia | 15 | 15 | 5 | 7 |

Indonesia (31 read, 30 structured) can replace any of them. Morocco, Lebanon, Senegal, Iran and Korea have fewer than ten recipes each. The licenses of 100 photos were checked: all allow reuse, most with credit and share-alike.

- Target: four or five approved recipes per country, about 50 in total. An empty country says so.
- Every imported recipe is reviewed by a person before publication. That is about 50 reviews for the owner.
- CC BY-SA asks for credit, a link to the license, a note of the changes, and the same license on adapted versions. The recipe page shows all four. A Phase 2 adaptation of such a recipe inherits the license.
- Each photo has its own license, checked and stored per image. A recipe without a usable photo gets a drawn plate, never an unrelated photo.
- MyPlate Kitchen (USDA) is kept as a later option: partner recipes and photos have unclear rights.
- Recipes that Claude writes would carry the AI-generated label, so they serve only as test and development data. They never fill the public catalog.

## Technical choices approved

| ADR | Choice | Reason |
|---|---|---|
| 025 | Uploads go through the API (10 MB limit) and images are served from the site's own address | Keeps the single origin of ADR 020 and storage unreachable from the browser. Replaces the separate upload and completion calls in API.md |
| 026 | SeaweedFS 4.59 in its single-container `mini` mode, telemetry off | Tried on 2026-12-28: signed read and write work, anonymous access and unknown keys are refused, about 100 MB of memory. Telemetry is on by default |
| 027 | Mailpit as the local email catcher | No email leaves the computer |
| 028 | Closed registration through single-use invitation links created by an administrator | The phase gate needs new accounts while registration stays closed |
| 029 | Search with PostgreSQL full text, trigrams and `unaccent` | Finds "creme brulee" and small typos without another service |
| 030 | Atlas drawn as SVG from Natural Earth shapes (`world-atlas`, `d3-geo`), beside an equivalent list | Works offline, needs no map provider, and the list serves keyboard and screen reader users |

New libraries: argon2-cffi, Pillow, boto3, React Hook Form, Zod. Motion waits until CSS is not enough.

## Slices

Each slice delivers database, API, interface, tests and documentation, then a commit with every check passing.

| # | Slice | Features | Done when |
|---|---|---|---|
| 1 | Accounts | F01 | Invited person registers, verifies, signs in and out, recovers the account, edits the profile |
| 2 | Recipe model and page | F04 part | A versioned recipe shows structured ingredients, steps, origin and license |
| 3 | Atlas and search | F02, F03 | Browse by country, filter, search; stable pages; empty and no-result states |
| 4 | Cooking mode | F04 | Scale servings, step through the method, run timers |
| | **Checkpoint A** | | The owner reviews the design of home, atlas, recipe and cooking mode |
| 5 | Media | F06 | Upload, check, resize and strip metadata; alt text and rights are required |
| 6 | Creator studio and approval | F05 | Draft, preview, submit, administrator approves; readers keep the old version meanwhile |
| 7 | Favorites and collections | F07 | Save, organize, private by default |
| 8 | Authorized import | F08 | Import, deduplicate, review, publish, retract |
| | **Checkpoint B** | | The owner reviews the imported recipes in the site |
| 9 | Phase gate | all | Full journey, security review, report |

Slices 1 to 8 run in order: each uses the tables of the earlier ones.

## Design of the main parts

**Accounts.** Passwords use Argon2id. The session cookie holds a random token whose hash is stored. State-changing requests need a CSRF token. Sign-in, recovery and registration are rate-limited in Redis. Recovery answers the same whether or not the address exists. The first administrator is created by a command, never by a default password.

**Recipes.** A recipe points to its published version. Editing creates a new version, and publication swaps the pointer in one transaction. Quantities are decimals with the original text beside them. Scaling is computed without AI. Servings and time may be unknown, as in most imported recipes: the page says so, scales by a factor (half, double) instead of by servings, and a time filter never presents such a recipe as a match. A line that cannot be scaled safely, such as "a pinch", stays unchanged and says so.

**Origin.** The server sets the origin: written by a user, imported, or AI-generated. Editing never removes it.

**Emails and background work.** An `outbox` row is written in the same transaction as the change, then the worker sends the email or processes the image. A retry never publishes twice. An email may be sent twice if the worker dies between sending and recording it, which is better than never.

**Media.** The type is read from the bytes. Images have a pixel limit, are re-encoded and lose their EXIF data. A draft's images are visible only to its owner and to administrators.

**Import.** One adapter for the Wikimedia APIs, with an allowlist of hosts and no redirects outside it. It sends one request at a time and obeys `Retry-After`: the service refused three parallel requests on 2026-12-28. Pages that do not parse cleanly go to quarantine with the reason. Retraction hides a recipe at once, then a tracked job removes its images.

## Tests

The matrix in [TESTING.md](../engineering/TESTING.md) applies to F01 to F08 at all four levels. Cases that deserve special care:

- One user can never read or change another user's draft, collection or image, including by direct address.
- Two publications at the same time leave exactly one published version.
- Two saves at the same time leave one favorite.
- A disguised file, an oversized image and a decompression bomb are refused.
- Import tests use recorded pages and never call Wikimedia.
- Playwright plays the gate journey: invitation, email, sign-in, browse, save, create, approve, cook.

CI also gains the secret and image scans that Phase 0 left open. Firefox and WebKit run at the phase gate.

## Out of scope

AI, embeddings, exclusions and allergens (Phase 2). Following, comments and moderation (Phase 3). Pantry and planning (Phase 4). Online deployment and administrator MFA come before any launch.

Anthropic and the open-source embedding model are recorded in ADR 008. Phase 1 needs no AI key.

## Risks

| Risk | Response |
|---|---|
| Imported recipes vary in quality | Quarantine, human review, small first corpus |
| No recipe has been test-cooked by the project | The page never claims it was; the review checks coherence |
| Few usable photos | Drawn plates by design, not as an error state |
| Phase 1 is large | Two checkpoints, and a working commit after each slice |
