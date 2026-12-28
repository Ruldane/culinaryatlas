# Phase 1, checkpoint A, 2026-12-28

Scope: slices 1 to 4 of the [Phase 1 plan](../PHASE-1-PLAN.md), features F01 to F04. Status: design and features F01 to F04 approved by the owner on 2026-12-28, who then asked for slices 5 to 8.

## What to review

The local site is at `http://localhost:5180` after `docker compose up -d --build --wait`.

| Screen | Address |
|---|---|
| Home | `/` |
| Atlas, then a country | `/atlas`, `/atlas/FR` |
| Search | `/recipes`, `/recipes?q=soup` |
| Recipe, with other servings | `/recipes/jollof-rice?servings=9` |
| Cooking mode, with a timer | `/recipes/jollof-rice/cook?step=3` |

## What exists

- **F01 Accounts:** by invitation, with sign in, sessions and password reset.
- **F02 Atlas:** a map and an equivalent list, one page per country.
- **F03 Search:** words, country, ingredients, time and difficulty, without accents. Close spellings are used only when no recipe has the exact words, and the page says so.
- **F04 Recipe:** quantities follow the servings. The cooking mode shows one step at a time, keeps its place after a reload and runs several timers.

## Results of `python scripts/check.py`

All 15 checks passed on the code of slice 4.

| Suite | Tests |
|---|---|
| Backend unit and API, file-size gate | 35 |
| Backend features, real PostgreSQL | 112 |
| Backend integration, real PostgreSQL and Redis | 6 |
| Frontend units and screens | 125 |
| Browser tests, desktop and mobile Chromium, production images | 82 |

The MCP server suite also passed. Nine screens were also measured at 320 px with reduced motion: no sideways scrolling and no running animation.

## Defects found and fixed on the way

- Quick presses on the arrow keys skipped a step change in the cooking mode.
- The plate of the last screen slid under the buttons on a wide screen.
- The country filter lost its value when the list of countries arrived late.
- A page that does not exist was asked for again several times before the error was shown.
- Titles jumped a level on the search page.
- The commit of slice 3 (`ac28485`) contains one screen test that failed on timing. The next commit (`e402b31`) fixes it.

## Choices for the owner to confirm

1. Cuisines, regions and specialties share one table, `terms`, instead of three. The API keeps its three documented addresses.
2. The address of a recipe uses its readable name (`jollof-rice`), not its identifier.
3. The API gained the parameters `term`, `difficulty` and `limit`, and the address `/ingredients`.
4. The 16 sample recipes were written by an AI. Nobody has cooked them, and each page says so.

## Limits

- A timer rings only while its tab is open.
- Only Chromium was tested, and no screen reader was used.
- The sound of a timer and the screen that stays on were not tried on a real phone.
- CI has not run on GitHub, and the secret and image scans are planned for slice 9.
