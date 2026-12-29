# Report: ten wonders, and tools for programs

Date: 2026-12-29. It follows the [report on My kitchen](2026-12-29-kitchen.md). The owner asked for ten playful features, one after the other, and for each feature to be a tool of the MCP server.

## Built

- F37 to F46, each on the site in English and French and over MCP. The [scope](../../product/SCOPE.md) says what each one does, and [CHOICES-3](../CHOICES-3.md) what was decided and what it does not do.
- Tools for the earlier features: pantry, meals, shopping lists, journal, passport, favorites, suggestions, dinners against waste, next purchase, table, timeline, cousins, basket, told recipe and rescue. [MCP](../../ai/MCP.md) lists them, with what stays on the site and why.
- Four permissions for tokens, ticked one by one: `kitchen:read`, `kitchen:write`, `household:read`, `household:write`.

## Corrected on the way

- A backup now holds the voices of the capsules. It only held the photos.
- Two pages used a color that did not exist and showed black. A test now checks every color name.
- On the weather page and the time machine, a choice could jump back for an instant on a busy computer. It now stays where it was put.
- Nine of the ten wonders stood at the bottom of My kitchen, among people and tastes, and no menu led to them. The owner could not find them. They now stand together, first in My kitchen, on the home page and under Wonders in the menu.
- The page of the wonders had one view and no explanation. It now has pictures or a list, the same choice as My kitchen. A question mark on each door says what the tool does, asks and gives, and the page of a wonder opens with that text until the person presses Got it. This lives in the browser only, so the MCP server does not change.
- The help could open alone when a page slid under a mouse at rest. It now waits for the mouse to move.

## Limits

- The site writes to nobody: the person gives the private link.
- A capsule is sealed for its guest and its writer, not encrypted: whoever runs the server can read it. Its voice is recorded on the site only.
- The climate table stays under the Open Database License.
- Collections, photos, translation and everything that speaks to other people are not tools.
- Nobody but the owner's own tests has used these pages.

## Commands and results

| Command | Result |
|---|---|
| `python scripts/check.py` | 15 steps out of 15 pass on the final version, browser journeys on desktop and phone included. The run before it failed on two steps, both corrected: a test file that was too long, and the choice that jumped back |
| `python scripts/check_security.py` | no secret, and no known weakness that already has a correction |

`check_browsers.py` and `rehearse_production.py` were not run again on this version.
