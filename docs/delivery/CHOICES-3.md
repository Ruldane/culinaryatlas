# Choices made alone, third part: the ten little wonders (F37 to F46)

The owner asked for these ten ideas on 2026-12-29, in this order, each one on the site and in the MCP server, and let the details be decided alone. The first parts are in [CHOICES](CHOICES.md) and [CHOICES-2](CHOICES-2.md).

## Common to all

- **Private links (F37, F38, F44, F46).** The guest needs no account. The secret has 256 random bits, stands after the `#` so that no log holds it, is shown once and is stored as a hash. It travels to the API in the header `X-Link-Secret`.
- **The site writes to nobody.** The person copies the link, shows its code to a camera, or opens their own mail program.
- **Two new permissions for programs:** `kitchen:read` and `kitchen:write`. They open the little wonders only, never the pantry, the journal's words, the messages or the account. No tool deletes, sends or publishes.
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
