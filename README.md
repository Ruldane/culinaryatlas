<div align="center">

# Culinary Atlas

**Cook your way around the world, one plate at a time.**

243 countries and territories. 1348 classic dishes. A pantry that plans dinner, a time machine, a restaurant for one evening, and a kitchen where everything moves.

![A recipe page: the foods turn around the plate, then fly to the basket](docs/images/alive.webp)

![Python 3.13](https://img.shields.io/badge/Python-3.13-20362b) ![FastAPI](https://img.shields.io/badge/FastAPI-20362b) ![React 19](https://img.shields.io/badge/React-19-20362b) ![TypeScript](https://img.shields.io/badge/TypeScript-strict-20362b) ![PostgreSQL 18](https://img.shields.io/badge/PostgreSQL-18-20362b) ![Claude](https://img.shields.io/badge/AI-Claude-b84b2a) [![License: MIT](https://img.shields.io/badge/License-MIT-b84b2a)](LICENSE)

[See it](#see-it) · [What it does](#what-it-does) · [Start](#start) · [How it is built](#how-it-is-built) · [Check](#check) · [Honest limits](#honest-limits)

</div>

## See it

| | |
|---|---|
| ![A recipe with its ingredients around the plate](docs/images/recipe.webp) | ![The atlas, with the countries that have recipes](docs/images/atlas.webp) |
| **Every recipe is a scene.** Its own ingredients turn around the plate, fall into the bowl when you tick them, and each step shows its gesture. | **The world is the menu.** Pick a country on the map and open its classics. |
| ![The basket, a shopping list by aisle](docs/images/basket.webp) | ![The sign-in page, a table that reacts](docs/images/sign-in.webp) |
| **Push to basket.** Several recipes become one list by aisle, for the right number of people, on a PDF to carry. | **Even the door is alive.** The plate fills as you type, and the cover shuts its eyes at the password. |

![The recipes, with nine kinds of dishes, a column of filters and large cards](docs/images/recipes.webp)

**What do you feel like?** Nine kinds of dishes, quick or slow, little work, a short list: each choice counts at once.

Prefer stillness? One button at the foot of every page calms everything, and the setting of your device does the same.

## What it does

**Discover**
- Browse by country on an atlas, or search by words, spelling mistakes, meaning, time, diet and foods to avoid.
- Filter as a cook thinks: quick or slow, little work, a short list, no meat or fish, and nine kinds of dishes.
- Meet the *cousins* of a dish: recipes from elsewhere that share its main foods.
- Collect a stamp in your *culinary passport* for each country you cook.

**Cook**
- A cooking mode with large steps, timers, and a voice that reads and listens.
- Change the servings, and every quantity follows.
- *Everything hot at once*: one timeline for several dishes, counted back from dinner.
- *Dish rescue*: say what went wrong at this step. If the food is dangerous, it says so before anything else.

**Plan and shop**
- A pantry with dates, filled by hand or from a photo of your shelves.
- *Nothing wasted*: dinners built around what expires first.
- *One thing to buy*: the single food that opens the most recipes.
- *A table for everyone*: dishes for guests who do not eat the same things.
- A week of meals, shopping lists, and the basket with its PDF.
- *What it costs*: choose your shop and see about what the basket costs there. Each price shows its page and its day, and nothing is guessed.

**Keep and share**
- Photograph a grandmother's handwritten card, or tell a recipe in your own words. Doubts come back as questions, never as inventions.
- A cooking journal: what you made, how it went, what to change next time.
- Write recipes with versions and photos, follow cooks, comment, send messages, report.

**Wonder**
- *Dinner together, far apart*: two distant kitchens on one clock, with a link and no account for the guest.
- *Edible postcards*: a dish, a few words and a stamp.
- *The time machine*: what each country could cook in any year from 1000 to 2000, with a source for each date.
- *The dish of your life*: tell a memory, answer a few questions, and meet the dish again, doubts included.
- *Around the world in 80 dinners*: a road, a map that fills, a notebook to print.
- *The duel of the grandmothers*: two versions of one dish. Only those who cooked both can vote.
- *The weather on the plate*: what people cook where the sky looks like yours.
- *A restaurant for one evening*: a menu in play money, bookings by link, and bills paid in songs.
- *The ghost recipe*: a dish that lost its name, and gives it back clue by clue.
- *The capsule*: a recipe, your words and your voice, sealed until the day you choose.

**Every day, together**
- *The shared home*: one pantry, one week and one shopping list for everyone who lives there.
- *The vote of the evening*: a few dishes, one vote each, and the site announces the winner.
- *The evening before*: "soak the chickpeas tonight", read in the recipe itself.
- *The site in the pocket*: it installs like an app, and your lists open in a shop without network.
- *The till receipt*: a photo, your look on each line, and the pantry fills with what you really paid.
- *What a plate costs*: on each recipe, with the prices of your own shop.
- *Cook once, eat all week*: one big pot on Sunday, spread over the free evenings, with what to freeze.
- *Little chefs*: what a child can do at each step, by age, and what stays with you.
- *The school of gestures*: touch "poach" in a recipe, and a drawing shows you.
- *The family book*: your recipes, photos and notes in a book to print and give.

**Ask**
- An assistant answers from the recipes of the site and links each one it used. It can adapt or translate a recipe, and fixed food safety rules read its answers.
- Nearly all of this is also a tool for your own AI, through an [MCP server](mcp) with 78 tools. You choose what each token opens. None of them deletes, sends or publishes ([list](docs/ai/MCP.md)).

The interface speaks English and French.

## Start

You need Docker with Compose 2.30 or later.

```bash
git clone https://github.com/Ruldane/culinaryatlas.git
cd culinaryatlas
cp .env.example .env    # then choose a POSTGRES_PASSWORD
docker compose up --build --wait
```

Open **http://localhost:5180**. Sample recipes, labeled as written by an AI, are already there. Then make yourself at home:

| Need | Command |
|---|---|
| An administrator account | `docker compose exec api python -m app.manage invite --administrator` prints a link |
| The classics of the world | `docker compose exec api python -m app.manage load-classics`, then approve them at `/admin/reviews` |
| Photos for the samples | `docker compose exec api python -m app.manage sample-photos` |
| The assistant | put `ANTHROPIC_API_KEY` in `.env` and start again ([more](docs/ai/ASSISTANT.md)). Without a key, the rest works |
| What waits or failed | `docker compose exec api python -m app.manage status`, or `/admin/status` |
| Follow file changes | `docker compose watch` |
| Stop, and keep the data | `docker compose down` |

The API describes itself at http://localhost:8010/docs, and the emails of the site land at http://localhost:8025. Photos load slowly on purpose, to respect Wikimedia: count an hour or two for all the classics.

## How it is built

```mermaid
flowchart LR
    B[Browser<br/>React] --> N[nginx]
    P[Your program] --> M[MCP server] --> A
    N --> A[API<br/>FastAPI]
    A --> D[(PostgreSQL 18<br/>words, spelling, vectors)]
    A --> S[(Photos<br/>SeaweedFS)]
    A --> R[(Redis)] --> W[Worker<br/>Celery]
    W --> D
    W --> S
    W --> E[Embeddings<br/>open model, local]
    W --> C[Claude]
    W --> K[Wikibooks, Wikipedia<br/>Wikimedia Commons]
```

Some choices that shape the code:

- **One application, small modules.** Each feature owns its folder. No source file passes 280 lines, and a check refuses longer ones.
- **The contract comes first.** The [OpenAPI file](contracts) is committed, and the typed client of the browser is generated from it.
- **Work cannot be lost.** A job is written in the same transaction as the change that needs it.
- **Honest data.** What a recipe does not say, such as its time, is estimated by the AI and labeled so. A food that nobody checked is never shown as safe for an allergy.
- **AI on a short leash.** A daily budget, limits for each person, sources for each answer, fixed safety rules, and a person who approves before anything is public.
- **No animation library.** Some forty foods are drawn for this project, a few paths each, and CSS makes them move.

| Folder | Content |
|---|---|
| [frontend/](frontend) | React application, and the nginx configuration that serves it |
| [backend/](backend) | FastAPI application and Celery worker, from one code base |
| [mcp/](mcp) | MCP server, a client of the API |
| [contracts/](contracts) | OpenAPI file shared by the backend and the frontend |
| [deploy/](deploy) | Configuration of the production door |
| [scripts/](scripts) | Checks, backups and the rehearsal |
| [docs/](docs) | Specification; start with [MASTER_PLAN.md](MASTER_PLAN.md) |

## Check

You also need Node 24 and Python 3.13 or later. Python packages stay inside Docker.

```bash
npm ci --prefix frontend
npx --prefix frontend playwright install chromium
python scripts/check.py            # everything, in parallel
python scripts/check.py --no-e2e   # without the browser tests
docker compose -f compose.test.yaml --profile e2e down    # stop the test stack
```

One backend test, for example:

```bash
docker compose -f compose.test.yaml run --rm --no-deps backend-tools pytest tests/unit/test_config.py
```

After a change of the API, update the contract and the typed client:

```bash
docker compose -f compose.test.yaml run --rm --no-deps backend-tools python -m app.openapi_export
npm run api:generate --prefix frontend
```

Before a release: `check_browsers.py` for Firefox and Safari, `check_security.py` for secrets and known flaws, both in `scripts/`, and the [load measure](docs/engineering/PERFORMANCE.md).

## Put it online

Read the [launch report](docs/delivery/LAUNCH.md), then [OPERATIONS](docs/engineering/OPERATIONS.md). Rehearse first: this script starts the production site under another name, destroys it, restores it, and removes what it made.

```bash
python scripts/rehearse_production.py
```

## Honest limits

- The site runs on one computer. It has never met the public.
- An AI wrote 1217 of the 1348 classics, and nobody has cooked them. The other 131 come from Wikibooks. All of them stay hidden until an administrator approves them.
- An AI also wrote the food safety rules, the list of allergens and the French texts. A specialist should read them before anyone relies on them.
- "Culinary Atlas" is a working title.

The whole list is in the [launch report](docs/delivery/LAUNCH.md), the state of the work in [PROGRESS](docs/PROGRESS.md), and the choices in [DECISIONS](docs/DECISIONS.md).

## Credits and rights

Recipes from the [Wikibooks Cookbook](https://en.wikibooks.org/wiki/Cookbook:Table_of_Contents) are under CC BY-SA 4.0, and each page names its authors. Photos come from Wikimedia Commons under free licenses, with their authors. Map shapes: Natural Earth. The table of the climates comes from CRU TS (Climatic Research Unit, University of East Anglia) and stays under the [Open Database License](backend/app/modules/weather/climate.LICENSE.md). Fonts: Caprasimo, Fraunces and Hanken Grotesk, OFL. The dishes in the pictures above: jollof rice by Noahalorwu, CC BY-SA 4.0; [tortilla soup](https://commons.wikimedia.org/wiki/File:Sopa_de_tortilla_con_chicharron_de_real_del_monte.jpg) by Elizabethcasasola, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0); [salsa verde](https://commons.wikimedia.org/wiki/File:Salsa_verde.jpg) by stu_spivack, [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0); [red lentil soup](https://commons.wikimedia.org/wiki/File:EgFoodLentilSoup.jpg) by Roland Unger, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0). Details in [RIGHTS](docs/product/RIGHTS.md).

The code is under the [MIT license](LICENSE): reuse it, change it, and keep the notice. This does not cover the work of other people. Recipes imported from Wikibooks, photos, fonts and libraries keep their own licenses.

Rules for contributors and agents are in [AGENTS.md](AGENTS.md).
