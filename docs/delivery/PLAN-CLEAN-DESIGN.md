# Plan: clean boundaries, one design system, a site people understand

Asked by the owner on 2026-12-30: a clean architecture, a design system without a flaw, and a new design wherever the site is ugly or hard to understand. Nothing changes in the API, the data or the permissions.

## What the audit found

Measured on the commit `eb9122b`, with the engineering skills of the owner (clean-architecture, design-system, application-ui) and photos of 63 screens.

| Area | Finding | Verdict |
|---|---|---|
| Backend files | No cycle between files, no commit and no query in the routes, `ruff` and `mypy` strict | Keep |
| Backend modules | Three pairs import each other (batches and planning, catalog and media, media and studio), `ai.agents` and `ai.orchestration` too | Fix |
| Backend layers | Five modules import `app.ai`, two adapters import modules. No test guards the direction | Fix, then guard |
| Frontend layers | Four pages borrow the style sheet of another page; `accounts`, `community` and `pocket` import each other, `basket` and `recipes` too | Fix, then guard |
| Loading | 85 pages in one bundle, although DESIGN.md asks for route based splitting | Fix |
| Styles | 9,228 lines of CSS. The page margin is written in 54 files, the page title in 35, 129 raw buttons, some twenty corner sizes | Replace by components |
| Type | The title font has no Vietnamese letters: "Cà phê trứng" is drawn with two fonts | Fix |
| Orientation | Eight equal links without a current page, three lines of menu on a phone, 35 identical cards in the kitchen, no way back | Redesign |
| Layout | Titles in four sizes and at three heights, half empty screens, "How it works" against the title | Redesign |

What already works stays: the colors, the drawn plates and foods, the atlas, the recipe page, the welcome table.

## Decisions

1. **Boundaries.** `core` < `infrastructure` < `modules` < `ai` < features that read everything < `api`, `worker`, `commands`. In the frontend, `lib` < `i18n` < `components` < `features` < `pages` < `app`. A test on each side fails when an import goes the wrong way or closes a circle.
2. **Tokens by role.** Colors, type, space, corners, shadows and layers live in `tokens.css`. No raw color outside, except in drawings.
3. **Components own the shared looks.** `Button`, `Page`, `PageHeader`, `Section`, `Panel`, `EmptyPlate`, `Tag`, `Segmented`. Their CSS sits in a cascade layer, so a feature can adjust them without a fight. ESLint refuses a raw `<button>` elsewhere. The large titles of home, atlas, recipe and welcome keep their own size.
4. **Five places.** Recipes, Atlas, Kitchen, Wonders, Ask. The current one is marked. On a phone they are a bar under the thumb. Basket, news and account stay at the top.
5. **The kitchen has rooms.** Five groups of at most six tools: plan, shop, cook, my book, home and people. Every tool page shows its group and its neighbors, so there is always a way back.
6. **One header for every tool.** Same place, same size, the drawing of its door, what it does in one line, and the help on the right.
7. **Fraunces completes Caprasimo**, which was drawn from it. Only the letters that Caprasimo lacks use it.
8. **Light only.** The owner prefers light interfaces.

## Order of work

- [x] Backend boundaries and their test
- [x] Frontend boundaries, lazy pages and their test
- [x] Tokens, fonts and base styles
- [x] Components, and a page that shows them all to administrators
- [x] Header, phone bar, room navigation
- [x] Home, kitchen and wonders
- [x] Every tool page on the shared header and page
- [x] Checks: unit, features, browser journeys on desktop and phone, contrast, 320 px

## Left as it is

Two long functions work and are tested, so they wait for a reason to change: `_kitchen` in the export of the data (81 lines) and `register_tasks` in the worker (71 lines).

## Not in this plan

A dark theme, a new brand, a CSS framework, new features, and any change to what the assistant does.
