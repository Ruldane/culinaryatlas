# Launch report, 2026-12-29

**The site is built and tested on one computer. It is not ready for the public.** What is missing is mostly not code: a key, a server, a person who reads the recipes, and one who knows the law.

## Ready

| Subject | Evidence |
|---|---|
| F01 to F36 are built | [PROGRESS](../PROGRESS.md), with the tests of each one |
| Every check passes | [Living atlas report](reports/2026-12-29-living-atlas.md) |
| Chromium, Firefox, Safari's engine, and phones | the same browser journeys in each |
| The production version starts, is destroyed and comes back from a backup | rehearsed on a developer's computer, in about 70 seconds |
| 10,000 recipes and 20 readers at once | [PERFORMANCE](../engineering/PERFORMANCE.md) |
| How to run it, go back, and answer an incident | [OPERATIONS](../engineering/OPERATIONS.md) |

## Must be done before the public comes

1. **Read real answers.** The key works locally, and the [first real answers and translations](reports/2026-12-29-real-answers.md) are good. No real photo was tried, and production needs its own key. Follow [ASSISTANT](../ai/ASSISTANT.md#before-opening-it-to-everyone). The site also works without a key: the assistant then only searches.
2. **Fill the catalog.** A new production site has no recipe: the samples are refused there. Load the classics with `load-classics`, or import from `/admin/imports`, then read each recipe and approve it.
3. **Have the food safety read by a specialist:** the temperatures, the refusals, and the list of foods and allergens. An AI wrote them.
4. **Have the privacy and rules pages read by someone who knows the law,** and add the name and address of the publisher. Then take the word "Draft" away.
5. **Choose and pay** a server, a domain and a mail service, then follow [OPERATIONS](../engineering/OPERATIONS.md).
6. **Connect an alert.** The site says when something is wrong, but tells nobody by itself.
7. **Choose the name, the look, and the license of the project.** "Culinary Atlas" is a working title.
8. **Read the [choices](CHOICES.md) made alone,** then tick the features in PROGRESS.

## Risks

| Risk | What exists | What remains |
|---|---|---|
| A dangerous recipe | fixed rules on the words, approval by a person, warnings | the rules find words, not every danger |
| An allergen is missed | "not checked" is never shown as safe; the original list stays with a translation | the list of foods can be wrong |
| The cost of the model | ceiling each day, limits by person, administrators only at first | real cost unknown |
| Abuse | invitations, limits, blocks, reports, a queue for administrators | no automatic filter; the limits were never tried with real people |
| The one server stops | backup each night, tested restore | up to 24 hours lost, no second server |
| A flaw in a program | scans, corrections taken at each build | somebody must build again each month |
| A photo or a text without rights | license and author kept, hidden at once on request | the site believes the license written on Wikimedia |

## Advice

Start with a few people you know, by invitation, with the assistant for administrators only. Open the rest once the first four points are done.

## Known limits

- The French texts were written by an AI and read by nobody. Emails, search and known foods stay in English.
- The voice was tested with a false microphone only. Firefox does not listen, and says so.
- The news stays on the site: no email.
- The questions that measure the search were written by an AI, so the 95% is optimistic.
- A new version stops the site for some seconds.
- Accessibility was checked by a program and with the keyboard, not by people who use a screen reader.
