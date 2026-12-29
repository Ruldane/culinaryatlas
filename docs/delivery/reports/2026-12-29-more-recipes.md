# Report: more recipes, estimates and filters

Date: 2026-12-29. It follows the [living atlas report](2026-12-29-living-atlas.md).

## Built

- 525 more dishes in 41 countries: 482 recipes written by an AI and 43 pages of Wikibooks. With the first ones, 1348 dishes.
- Every one of the 1217 written recipes says what kind of dish it is.
- The AI estimates the servings, time, difficulty and kind of dish that a recipe does not say. The page says that it is an estimate.
- `/recipes` has large cards, a row of nine kinds of dishes and a column of filters. On a phone the filters open with a button.

## Photos

- An AI looked at the 415 new photos that were found, and at the articles that several dishes share. It removed 16 that show raw meat, a market stall or another dish.
- 841 written recipes now ask for a photo. The others keep their drawn plate.

## Commands and results

| Command | Result |
|---|---|
| `python scripts/check.py` | every backend, MCP, screen, format, type and size step passes. One MCP file needed formatting: corrected, then that step passed |
| Browser tests in that run | 138 of 144 passed. The computer was busy with other programs, and six long journeys ran out of time |
| `npx playwright test --workers=2` | 142 of 144 passed. The two others ran out of time, and passed when run alone |
| [GitHub, on a computer of its own](https://github.com/Ruldane/culinaryatlas/actions/runs/52492648273) | everything passes, the browser journeys included |
| `python scripts/check_security.py` | no secret, and no known weakness that already has a correction |

The browser tests found one real defect on the way: on a phone, the page was wider than the screen. The frame of the site is corrected, and a test now measures it.

## Limits

- Nobody has cooked these recipes, and they wait for the owner's approval.
- Marmiton, CuisineAZ, BBC Good Food, Allrecipes and Serious Eats refuse automated reading. The filters come from 750g and Cookpad, which could be read, and from general advice about filters.
- "No meat or fish" goes as far as the food list knows.
- `check_browsers.py` and `rehearse_production.py` were not run again on this version.
