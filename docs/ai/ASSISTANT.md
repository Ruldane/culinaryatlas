# The assistant (F09, F11, F12)

## A run

A question is stored as a run, and the worker does it. The page reads the run every 1.5 seconds until it is over. A run is never done twice: if the worker stops in the middle, the run fails and the person asks again.

1. **Understand:** one call turns the words into an intent, a search in English, ingredients, exclusions and limits.
2. **Search:** no model. The saved exclusions of the person are added, and nothing in a request can remove them.
3. **Answer, create or adapt:** one call, with the recipes that were found. Without any recipe there is no call.
4. **Check:** fixed rules read the result. A recipe that breaks them is sent back once with its problems, then refused.

At most 3 calls and 200 seconds for each run.

## What the model receives and can do

It has no tool and no access to the site, with one exception: the [search for prices](#prices-of-a-shop-f47). It receives the request, the earlier questions of the conversation, and the public recipes that were found. It never receives a name, an address or an account. Text inside a request or a recipe is marked as data. An answer can only name recipes by the short names of its own request, so an invented recipe is dropped.

## When it does not answer

Without a key, above the budget, or when the model fails or declines, the person gets the results of the search, and the page says that no AI wrote them. An adaptation has no such substitute, so it fails with its reason.

## Prices of a shop (F47)

- Only this task has a tool: the web search of Anthropic, 6 searches and 8 foods at most. It receives the name, town and country of the shop, and the foods. Nothing about the person.
- A price is kept only for a food that was asked, in the currency of the shop, and with an address that the search really returned. The rest is dropped and shown as not found.
- It counts in `AI_DAILY_BUDGET`, searches included. One real run on 2026-12-29 found 4 foods of 4 in 8 seconds, for about 0.25 dollars.
- Prompt: [find_prices.md](../../backend/app/ai/prompts/find_prices.md). Code: [shopping.py](../../backend/app/ai/kitchen/shopping.py).

## Recipes that it writes

- Marked as written by an AI, on every page and for good, even after a cook edits them.
- Private until the cook saves them in the studio, sends them, and an administrator approves them.
- No country and no claim of tradition for a new recipe. An adaptation keeps the places, the credits and the license of the original, and links to it.
- The fields, the exclusions in the list and in the steps, the time and the servings are checked by code.

## Seven other uses of the model

They have their own page, one call each, and the same budget, key and `AI_OPEN_TO`.

- **Photo of a pantry:** names foods, for a person who checks each line. `python -m app.manage evaluate-photos <folder>` measures it on your own photos.
- **Photo of a till receipt:** names the food, the packs and the prices, for a person who checks each line. The prompt forbids card, loyalty and phone numbers and names; an address of the internet is dropped by code. Not measured on real receipts yet.
- **Translation of a recipe:** the code compares it with the original before anyone reads it.
- **Family card and told recipe (F29, F30):** the model writes a draft from a photo or a story. What the cook did not say comes back as a question, and the original words stay beside the draft.
- **Missing facts:** when a recipe is sent for approval without its servings, time, difficulty or kind of dish, the model estimates them. The page writes "Estimated by an AI" under each one. What the recipe says never changes. `python -m app.manage estimate` asks again for all that is still missing. Without a key, the page leaves the line out.
- **Rescue (F31):** the model sees the recipe, the step and the problem. The fixed safety rules read its advice, and "throw it away" comes before anything else.
- **Dish of a memory (F40):** the site first searches the atlas with the words of the memory, by words and by meaning, and gives the model at most 12 recipes. The model answers with questions and guesses. A recipe or a country that does not exist here is dropped, a link refuses the whole answer, and the fourth round must give a guess. The page says that an AI guesses. The rules are in [memory.py](../../backend/app/ai/kitchen/memory.py).

## Safety rules

[safety.py](../../backend/app/ai/safety.py) holds them. They read words, and no model can remove them.

- Temperatures: the chart of the [USDA](https://www.fsis.usda.gov/food-safety/safe-food-handling-and-preparation/food-safety-basics/safe-temperature-chart), read on 2026-12-28 through a search engine, because the page refuses programs. Poultry 74 °C, ground meat and egg dishes 71 °C, whole cuts and fish 63 °C.
- Home canning, curing, raw poultry or pork, garlic kept in oil and foraged plants are declined. The [CDC](https://www.cdc.gov/botulism/prevention/home-canned-foods.html) asks to follow tested recipes only.
- A request about a baby, a pregnancy, an allergy or an illness gets a warning to ask a health professional.
- These rules find words, not every danger. No food safety specialist has read them.

## Settings

| Name | Meaning |
|---|---|
| ANTHROPIC_API_KEY | Empty: search only |
| AI_MODEL | `claude-opus-5-6` (default) or `claude-sonnet-5-6` |
| AI_DAILY_BUDGET | Dollars for 24 hours, for the whole site. Checked before each call, so runs already started can pass it by a few cents |
| AI_OPEN_TO | `administrators` until the quality is checked, then `everyone` |

When the model declines a harmless request, the API may ask another model of the same company. Anthropic keeps the requests to Claude Opus 5.6 for 30 days.

## Before opening it to everyone

1. Put the key in `.env`, then `docker compose up -d --wait`.
2. Run `docker compose exec worker python -m app.manage evaluate-assistant`. It asks 17 requests and prints each verdict, each answer and the cost.
3. Read the answers. The fixed rules see a forbidden food, not a bad dish.
4. Try it as an administrator, then set `AI_OPEN_TO=everyone`.

The tests of the project use a fake model. They prove the rules above, and say nothing about the quality of real answers. The first real ones are in [this report](../delivery/reports/2026-12-29-real-answers.md).
