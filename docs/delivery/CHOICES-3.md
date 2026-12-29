# Choices made alone, third part: the ten little wonders and the prices (F37 to F47)

The owner asked for these ten ideas on 2026-12-29, in this order, each one on the site and in the MCP server, and let the details be decided alone. The first parts are in [CHOICES](CHOICES.md) and [CHOICES-2](CHOICES-2.md).

## Common to all

- **Private links (F37, F38, F44, F46).** The guest needs no account. The secret has 256 random bits, stands after the `#` so that no log holds it, is shown once and is stored as a hash. It travels to the API in the header `X-Link-Secret`.
- **The site writes to nobody.** The person copies the link, shows its code to a camera, or opens their own mail program.
- **Two new permissions for programs:** `kitchen:read` and `kitchen:write`. They open the little wonders only. The pantry and the journal have two permissions of their own, `household:read` and `household:write`. Messages and account stay closed. No tool deletes, sends or publishes.
- Everything is in the copy of one's data, and leaves with the account.

## Dinner together, far apart (F37)

- One host with an account and one guest with a link. The guest gives a first name.
- The clock is the server's: a phone can be wrong by minutes.
- The steps come from the timeline of F35, so estimates stay labeled as estimates.
- The host alone can move the hour. A dinner is forgotten 30 days after its hour, 20 at most for one person.
- Each screen asks for news every 5 seconds. A permanent connection would be faster and is not worth its weight here.

## Edible postcards (F38)

- A button opens the card, not the visit: mail programs open links in advance.
- No link inside a card, because it opens without an account and must not carry anyone elsewhere.
- Whoever receives a card can delete it. The sender learns that it was opened, and the page says so before.
- 90 days, 100 cards at most, 30 a day.

## The time machine (F39)

- 116 foods, 437 dates and 80 sources, in one file that people can correct. About 70 foods are independent; the others, such as passata, follow the food that they are made of.
- A date is the first record found in one of 18 parts of the world, not in each country. The page says so.
- An AI agent read the sources. Eight of the most visible claims were read a second time: six hold, the note about cocoa was corrected, and the source of the first maize in Spain refused that second reading.
- Left out: ten dates whose source was Wikipedia, named no place, or doubted itself.
- Silence means "no source here", never "always there". Where a food was before the year 1000 rests partly on general knowledge.
- A recipe that offers a choice, "butter or oil", counts with both.

## The dish of your life (F40)

- A round is one paid request to the model, and four rounds are the most.
- Three questions at most in a round. An empty answer is allowed: forgetting is part of the game.
- A guess says "strong", "possible" or "faint", and why. It links to a recipe only when the atlas has this very dish.
- The words of the memory go to the AI provider, as those of the assistant do. The site forgets them after 7 days.

## Around the world in 80 dinners (F41)

- The road is written by hand, from neighbor to neighbor, and always toward the east. It is an opinion, not a fact.
- It keeps the countries that have a public recipe on the day of departure, 80 at most. With fewer countries, the page says how many.
- The stops can be cooked in any order, and the journal alone decides what is done. Nothing is written twice.
- The notebook can be printed at any time, not only at the end.
- The MCP tool gives titles and dates. The private notes of the journal stay on the site.

## The duel of the grandmothers (F42)

- A duel holds no free text and no name, so there is nothing to moderate.
- The site cannot taste: it trusts the journal. Someone can write a dish that they did not cook.
- The score is hidden until the person votes, so that it does not lead them.
- The site does not check that the two recipes are one dish. The person who starts the duel decides.
- A deleted account takes its votes away. Its duels stay, without a name.

## The weather on the plate (F43)

- The person says what they see. The site asks no weather service and does not learn where they are.
- The table holds the usual months of whole countries, from 1991 to 2020. A large country has many climates, and only their mean is here.
- The climate data has its own license (ODbL), written next to the file.
- "Rain" means a month of 100 mm or more, "sun" a month under 50 mm. These limits are my choice.

## A restaurant for one evening (F44)

- Prices are smiles, songs, hugs or stories. No real money can be written, and no payment exists.
- What a guest must avoid can say something about their health. Only the host reads it, the page says so before they write it, and it goes 30 days after the evening.
- The MCP tool gives the number of seats left, but neither the names of the guests nor what they avoid.
- The site writes to nobody. The host sends the link, and warns the guests when a table is cancelled.

## The ghost recipe (F45)

- No AI: the clues come from the recipe itself. The foods that most recipes share come first, then the country, then the steps.
- The words of the name are hidden in the clues. A clue can still give much away: that is the game.
- The allergens are shown before the first clue. They are read from the names of the ingredients, like everywhere on the site, and are not a guarantee.
- One wrong letter or a plural is forgiven. A translation or another name of the same dish is not.
- Over MCP the assistant does not know the name either.

## The capsule (F46)

- The author cannot read a closed capsule on the site either. The copy of their data (privacy page) does hold the words, because the law gives them that copy.
- A capsule is not encrypted with the key of a person: whoever runs the server could read it. The page does not promise more.
- It lives as long as the site and the account. A capsule for 30 years needs a site that lasts 30 years.
- The voice is recorded by the browser: two minutes, 5 MB at most, in a private store. The database backup holds the words; the store of files has its own backup.
- A voice cannot be recorded over MCP. The tool closes words, and the site adds the voice.
- The words are required, so that someone who does not hear can read the capsule.

## What the basket costs (F47)

- Always "about": nobody knows the price at the till. A food without a price is listed, never guessed.
- Two amounts: what is paid at the till, in whole packets, and the part that the dishes use.
- When units do not compare (three courgettes, a price for a kilo), one packet is counted and the page says that it is rough.
- A price is called old after 60 days. The price that the person wrote is not replaced before that day.
- 10 shops for each person, 8 foods in each search, 10 searches in an hour.
- The chosen shop stays in the browser. The shops and their prices are private: they are not shared between people.
- The currency follows the country, and can be changed.
