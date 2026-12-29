# Choices made while finishing the project

On 2026-12-28 the owner approved F01 to F04, then lifted the phase gates: the remaining features are built to the end without waiting, and the details are decided along the way. Every such choice is listed here for the owner's final review. Anything that spends money, leaves the computer or goes online still needs an explicit yes.

The choices about F27 to F36, the basket, the classics and the animations are in the [second part](CHOICES-2.md), and those about the ten little wonders and the prices, F37 to F47, in the [third part](CHOICES-3.md). The [fourth part](CHOICES-4.md) covers F48 to F57.

## Whole project

- The Anthropic key came last, on 2026-12-29. The first real answers are in [this report](reports/2026-12-29-real-answers.md). The tests still use fake answers.
- Imported recipes wait in the review queue until the owner publishes them.
- Finished features are marked "built" in [PROGRESS](../PROGRESS.md). Only the owner's review ticks them.

## Photos (F06)

- One photo per recipe version. Its description, its author and its license belong to the version, so the administrator approves them together with the text.
- The file is the body of one request, with no upload form or signed address. The API reads the type in the file itself and stops at 10 MB. This replaces the three addresses sketched in [API.md](../architecture/API.md).
- The worker keeps only the pixels: three WebP copies, without place, camera or comments. The original is deleted.
- A photo is public only while a public recipe shows it. The browser asks again each time (`no-cache` with an ETag), so a withdrawn photo disappears at once.
- A photo that no recipe uses is deleted after 7 days.
- On the page, the photo is served in the well of the drawn plate. A recipe without a photo keeps the drawing.

## Studio and approval (F05)

- A draft is kept as the cook wrote it, even incomplete. It becomes a recipe version only when it is sent, and a version never changes afterwards.
- Saving is a button, not automatic: two open windows could otherwise overwrite each other. The page warns before unsaved words are lost, and the server refuses a save that started from older words.
- While a recipe waits for approval it cannot change. The cook can take it back. The administrator approves the exact version that was on the screen.
- The address of a recipe follows its title until the first publication, then never changes.
- Only the cook edits a recipe. Administrators edit only the recipes without a cook, such as imports. They can hide any recipe at once, with a reason, and show it again.
- Deleting is immediate and for good, after a second question. The photo goes too. The record of the decisions stays.
- "Fresh tomatoes, chopped" is searched as "tomato". Words that change the ingredient, such as smoked, ground or milk, are kept.
- React Hook Form holds the lists of the editor. Zod was not added: the server already checks every rule and names the fields.

## Favorites and collections (F07)

- Both are always private. Sharing a collection would need moderation, and nothing asked for it.
- The last recipe added comes first. There is no manual order.
- A recipe that an administrator hides leaves the lists, and comes back if it is shown again.
- "My kitchen" gathers every personal page, so that the header stays short.

## Import of recipes (F08)

- The only source is the Cookbook of Wikibooks, under CC BY-SA 4.0. The license that the site declares is checked at every import, and the revision that was read is kept.
- A page becomes a whole recipe or it is refused with a reason. On 269 pages read on 2026-12-28, 204 could be imported. Most of the others have no opening words.
- What is not clear stays unknown: a range of servings, a range of times, or a quantity such as "1 cup or 240 ml".
- Repeated measures, such as "1 cup (240 ml)", are left out because they would become wrong when a cook changes the servings. The credits say so.
- A photo is taken only under CC0, CC BY, CC BY-SA or in the public domain, with its author. Otherwise the recipe comes without a photo.
- An imported recipe has no owner. Administrators read, correct, approve, hide or delete it. A page whose recipe was deleted is never imported again.
- One request at a time, with a pause, and the delay that the site asks for. The program names itself without naming its owner.
- When the site says "slow down", the whole import stops for as long as it asks, or 10 minutes when it does not say.
- The browser tests never call the real site. The whole path is tested through the API with the real worker code and a page prepared by the tests.

## What can I cook, and allergies (F10, first part of F20)

- No AI takes part. A list of foods written by hand (`foods.txt`) says what each food is and which groups it belongs to: the 14 allergens of the European Union, then meat, pork, alcohol and honey.
- The list was written by an AI and tried on 448 real ingredient lines. No food specialist has read it. Each page says that it is not a guarantee.
- A food that the list does not know is "not checked", never "free of". So are foods that change with the maker, such as stock or curry paste.
- A recipe that contains what a person leaves out is never suggested. A recipe with an ingredient that is not checked stays, with a warning. Hiding those too would hide nearly every stew.
- The first recipe is the one that uses the largest share of its ingredients from what is there, then the one with the fewest missing. Water, salt, pepper, oil and sugar do not count.
- Saved exclusions apply to suggestions only. The search and the atlas still show every recipe, and the recipe page warns.

## Search by meaning (F09)

- The model and its measures are in ADR 031 of [DECISIONS](../DECISIONS.md). It runs on the owner's computer, and no text leaves it.
- It feeds the assistant. The search page keeps its exact words, because a reader expects them there.
- The vectors are computed by the worker after a publication. Until then, and whenever the model does not answer, the words alone are used.
- The measure publishes the waiting recipes inside a transaction that is always undone.

## The assistant (F09, F11, F12)

How it works, its safety rules and its settings are in [ASSISTANT](../ai/ASSISTANT.md).

- The page asks for the result every 1.5 seconds instead of receiving it word by word. A recipe is only useful once it was checked, and nothing unchecked is ever shown.
- Without a key the assistant still searches. With a key, the real model answers administrators only, until the owner has read the results of `evaluate-assistant`.
- 2 dollars a day at most for the whole site, 30 requests an hour and one at a time for each person. All are guesses to adjust.
- An adaptation of an imported recipe keeps its license and credits. The rule that only imports have a source was relaxed for this.
- Another machine is named in the steps. There is no separate table of equipment, because nothing would read it yet.

## MCP and access tokens (F26)

- Each person creates tokens for the programs they trust, and chooses what they open and for how long, 90 days at most.
- The tools run on the computer of the person, over stdio. A server reachable from the network was left out: it needs its own security study.
- A token never opens the account, the studio, the conversations as a list, or the administration.
- What a person saved as left out also applies to a program that uses the token.

## Community (F13 to F17, F21)

- Nobody receives messages before accepting them. The choice is "nobody" or "the people who follow me". The person who was written to can answer.
- The end of a follow, a refusal or a block closes the conversation for both. What was said stays readable, except for the person who blocks, who no longer sees it in the list.
- Messages are kept until one of the two accounts is deleted. They cannot be changed or taken back.
- A block is silent, and acts in both directions: no follow, comment, reaction or message between the two, and neither reads the comments of the other. The public recipes stay public.
- A comment appears at once, without approval. Comments are text only, with no answers to answers.
- 20 comments, 60 messages and 10 messages with a link each hour, 20 reports a day. All are guesses to adjust.
- The page asks for new messages every 8 seconds and for news every minute. Nothing is sent by email.
- An administrator reads a private message only when one of the two reports it, and then only that message.
- An administrator can change nothing, hide, or close the account. The author reads the reason, but not who decided or who reported. The author can answer once, and an administrator can undo any decision.
- A closed account cannot sign in, so its owner cannot answer on the site. The recipes of a closed account stay until an administrator hides them.
- Nobody can close the account of an administrator from the site.

## Pantry, meals and shopping (F18, F19, F20, F25)

- The date of an item is the one that the person reads on the package. After it, the item is marked and no longer counts for meals or shopping. The site never says that food is good or bad.
- The same thing with the same unit and date is one line, whose quantity grows.
- Meals are planned by day, with four slots. The servings start from the size of the household.
- A shopping list adds only the same words: shallots are not bought as onions. Weights, volumes and counts stay on separate lines, because no density is invented.
- A cup is 240 ml and an ounce 28.35 g. In a range such as "2 to 3", the larger number is bought. What is counted is rounded up.
- Salt, pepper, oil and sugar, and what the pantry seems to have, go under "Check at home first". Water is never on the list.
- A plan never changes the pantry. What was bought goes there when the person asks.
- Suggestions are not personal until the person agrees. They compare countries, ingredients and followed cooks, with a reason for each recipe. No model takes part.

## Photo, languages, measures and voice (F22, F23, F24)

- The photo of a pantry is reduced to its pixels, sent to the model, then deleted. The list of foods goes after one day. Nothing enters the pantry before the person confirms it.
- A food that the site does not know, or that the model doubts, is not ticked. The site never reads a date or a freshness in a photo.
- Photos used to measure the model stay out of the repository: they show real kitchens.
- The interface exists in English and French. English stays the default, whatever the language of the browser. The choice is kept in the browser.
- One translation for each version and language, shared by all readers. Someone allowed to use the model asks for it.
- The code refuses a translation with another number of lines or steps, other numbers in the text, or a new link. The original is then shown. Quantities, units and times always come from the original.
- Emails, the search and the list of known foods stay in English. The French page asks for foods in English.
- Cups, ounces and pounds become ml and g, and Celsius is added after Fahrenheit. Cups become volumes, never weights, because no density is invented. Spoons stay.
- Reading aloud and listening are done by the browser. Listening starts after a consent, because some browsers send the sound to their maker. Only a phrase that is exactly a command counts.

## Accounts, privacy and operation (Phase 5)

- The second proof is required for administrators in production, and offered to everyone. It is off for administrators on a developer's computer.
- Someone who loses the phone and the recovery codes needs the operator, who runs `reset-second-factor`. Recovering the password does not turn the second proof off.
- An account is deleted at once, without a waiting period. Its recipes and messages go too, for everyone. An email says it was done.
- The last administrator cannot leave.
- The export holds the messages of both people, because the person can already read them on the site.
- Delays: 180 days for the assistant, 90 for the news, 1 year for closed reports, 2 years for decisions. All are guesses to have checked.
- The pages "Privacy" and "House rules" are drafts, and say so. Someone who knows the law must read them, and the name and address of the publisher are missing.
- The state of the site is a page and a command. Nothing sends an alert by itself: the command answers 1 when something is wrong, for the monitoring that the host offers.
- Production is one server with Docker Compose, not a cluster: the site is small, and one person can operate it. A new version stops it for some seconds.
- Caddy is the door, because it renews certificates by itself. nginx keeps serving the pages, as in development.
- One backup each night, kept 30 days. Losing a day of writing is accepted.
- One address can search 240 times a minute and ask what to cook 60 times. People who share an address, in a school for example, share the limit. A guess to adjust.
- Caddy is compiled here for as long as its image waits for security corrections, and the site is served by the official nginx image.
- The search by meaning reads every vector, without an approximate index: exact, and fast enough for this catalog.
- The rules page links to the licenses of the fonts and the programs.
