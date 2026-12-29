# The living atlas, 2026-12-29

Scope: F27 to F36, the basket with its PDF, classics of nearly every country, photos, and a site that moves. The choices are in [CHOICES, second part](../CHOICES-2.md).

## What was added

| Subject | Where to see it |
|---|---|
| Cooking journal and passport (F27, F28) | `/journal`, `/passport`, and "I cooked it" under each recipe |
| Family card and told recipe (F29, F30) | `/family` |
| Dish rescue (F31) | the button in the cooking mode |
| Nothing wasted, one thing to buy (F32, F33) | `/waste`, `/next-buys` |
| A table for everyone (F34) | `/table` |
| Everything hot at once (F35) | `/timeline`, or the link in the basket |
| Cousins around the world (F36) | at the foot of each recipe |
| Basket and PDF | "Push to basket" on each recipe, then `/basket` |
| Classics to approve | `/admin/reviews`, by country |

## The classics

- 243 countries and territories, 823 dishes: 88 pages of Wikibooks and 735 recipes written by an AI.
- Eight AI agents wrote them, one for each part of the world. A program then checked every file: units, times, foods named in the steps, temperatures for poultry and ground meat, no dish twice, an article for each dish.
- 441 recipes ask for the photo of their article. An AI looked at 437 of them, and removed 14 that showed a plant, a market or a person instead of the dish. The rest have a general article, or none, and keep their drawn plate.
- **Nobody cooked anything.** The choice of the dish is less sure, because no article names it, for: Christmas Island, the Cocos Islands, Timor-Leste, the Falklands, Saint Pierre and Miquelon, Anguilla, Saint Barthélemy, Saint Martin, Sint Maarten, Montserrat, the Turks and Caicos, the British Virgin Islands, Bonaire, Kiribati, Palau, Micronesia, Wallis and Futuna, New Caledonia, Burundi, Turkmenistan and Tajikistan. Read those first.
- Left out on purpose: protected animals, whale, seal, bat, and long fermentations.

## Commands and results

| Command | Result |
|---|---|
| `python scripts/check.py` | every step passes: 967 backend tests (243 of them check one file of classics each), 37 MCP tests, 294 screen tests, 142 browser tests |
| `python scripts/check_security.py` | no secret in the history, no late correction. Flaws without a correction remain in the base images, 2 of them critical |
| The three helps with the real model | a handwritten card in French, a told soup, and rice left out all night: three good answers, about 10 seconds each |
| Animations | 60 images a second, at most 11% of a processor core |

Two full runs failed before the one that passed. Three browser tests failed in the first: two did not know that an approval now opens the next recipe, and one ran out of time on a busy computer. A test of the worker failed in both, because it measured the slow start of the worker with its answer. The tests were corrected; no check was removed.

## Found and corrected on the way

- A told quantity such as "2 pots" was written twice. The instructions to the model now forbid it.
- "Do not eat it" came without a reason when the site decided alone.
- The first run on GitHub caught the words of a button in the middle of a fade, too pale to read. Buttons do not fade any more, and a test keeps it so.
- The second run on GitHub failed too: one test of the pantry read a field before it was emptied, and two journeys ran out of time. The test now waits for the field. On GitHub, two journeys run at once instead of four, each with 60 seconds instead of 20. What they verify did not change.
- Courgettes were drawn as carrots, and butter beans as butter.
- The link of the basket had a name that did not match its visible words.


## Not done

- `check_browsers.py` and the rehearsal of production were not run again for this work.
- Nobody has tested a recipe, and no specialist has read the food safety.
- The shared household is not built: it changes who may read what, so it needs the owner's decision.
- The French texts were written by an AI.
