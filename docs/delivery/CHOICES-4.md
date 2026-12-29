# Choices made alone, fourth part: the kitchen of every day (F48 to F57)

The owner chose these ten ideas on 2026-12-29 and asked for all of them without a stop. The [third part](CHOICES-3.md) covers F37 to F47.

## The shared home (F48)

- One home for each person, 8 people at most, everyone with the same rights. Only the one who has been there the longest can take someone out.
- Shared: pantry, meals of the week, shopping lists. Never shared: shops and their prices, exclusions, tastes, favorites, journal, messages.
- Nothing moves: each row still belongs to the person who wrote it, and the others may read and change it. When someone leaves, they take their own rows with them and no longer see the rest.
- The way in is a link, valid for 7 days and for one person. The page says who sees what before anybody joins, and nothing is shared until they say yes.
- The number of people of the household stays a choice of each one: a home can also feed guests.

## The vote of the evening (F49)

- Two to four dishes, or none, and then the site chooses three that everyone in the home can eat. One vote at a time.
- Nobody sees the score before the end, and anyone can change their mind until then. The last vote closes it, or the hour does. With equal scores, the dish proposed first wins, and the page says so.
- Everyone reads the winner in their news. One button puts it in the meals of the week: the site plans nothing by itself.

## The evening before (F50)

- Fixed rules read the steps and the lines of each planned recipe: no model. They look for soaking, marinating, chilling and resting of 5 hours or more, for words such as "overnight", and for what is frozen.
- On the 9,858 steps of the catalog of 2026-12-29, the rules found 122 steps. The 55 that were read by eye were right; one that was looked for by hand and missed only describes a result.
- The words of the recipe are shown as they are. "Better" is said when the recipe leaves the choice.
- The news of the site comes from 14:00 UTC the day before, once for each meal. The site wakes nobody up: the calendar file does.
- A thing in the freezer is a choice in the pantry. Thawing is always "in the fridge".

## The site in the pocket (F51)

- The worker of the browser ([sw.js](../../frontend/public/sw.js)) is written by hand, in one short file, without a library.
- The network always comes first. Kept: the last 100 recipes that were opened, their pictures, the lists, the pantry, the week and the reminders. Nothing else opens without network, and the page says so.
- Only ticks can be made without network. They wait on the device and are told as soon as the site answers. The last word wins, also when two people tick the same line. Adding a line needs the network.
- Signing out, or another person signing in, erases everything that was kept, waiting ticks included.
- The token of the session is never kept, so nothing can be changed with a kept page alone.
- A phone installs the site from an HTTPS address only. On `localhost`, a computer can.

## The till receipt (F52)

- The photo is read by the model of the site, with the same key, budget and `AI_OPEN_TO` as the photo of the shelves, and deleted once read. Without the model, the same page takes lines by hand.
- Nothing enters the pantry before the person has seen every line. Lines that the model doubts start without a tick.
- The price kept is that of one pack: the price of the line divided by the packs. It counts as a price that the person read: nothing found online replaces it for 60 days. An older receipt never replaces a newer price.
- Without a shop, the pantry fills and the prices are not kept. A name on the paper that looks like a shop of the person chooses it in the list; they can change it.
- A program reads the receipt itself and sends the lines. The same receipt sent twice fills the pantry twice, and the tool says so.

## What a plate costs (F53)

- Only the part of each packet that goes in the dish counts, whatever is at home: what is there was paid too. The basket keeps its own way of counting, by whole packets.
- A food without a price is named, and the amount then says "or more". Salt, water and the like are named and not counted.

## Cook once, eat all week (F54)

- The delays are the strictest of three official sources: 48 hours in the fridge and 24 for rice ([Food Standards Agency](https://www.food.gov.uk/safety-hygiene/student-guide-to-food-safety-and-hygiene)), 3 days ([Anses](https://www.anses.fr/fr/content/comment-bien-conserver-ses-aliments-et-ne-pas-interrompre-la-chaine-du-froid)), 3 to 4 days ([USDA](https://webarchive.library.unt.edu/web/20120915114427/http:/www.fsis.usda.gov/PDF/Leftovers_and_Food_Safety.pdf)). The site keeps 2 days, and 1 for rice, fish and shellfish. What is eaten later is frozen on the day of the cooking.
- The server alone decides between fridge and freezer. A portion that moves is decided again, and one that waited in the fridge can not be put off beyond its delay.
- A raw dish, or one that nothing heats, is refused. On the 1,421 recipes of 2026-12-29 the rules refuse 38. Fixed words, no model: they are careful, so they can also refuse a dish that would keep.
- With one dish, one day out of two; with several, they take turns. Days that are taken are skipped, within four weeks.
- The shopping list buys on the day of the cooking, for all the portions. Soaking is told once, and thawing the evening before each frozen portion.
- **Before the site opens to the public, a person who is competent in food safety must read these rules and the texts of the page again.** They were written from the sources above, without such a reading.

## Little chefs (F55)

- Three groups of ages, from the advice of public extension services ([Illinois](https://extension.illinois.edu/food/kids-kitchen), [Kansas State](https://bookstore.ksre.ksu.edu/download/healthy-connections-cooking-with-kids-at-every-age-fact-sheet_MF3732), [Clemson](https://hgic.clemson.edu/factsheet/kids-in-the-kitchen/)): washing, mixing and tearing from 3; whisking, cracking eggs and soft food with a small knife from 6, with an adult; simple work at the stove from 9, with an adult. Hot oil, caramel and flames are for the adult at any age.
- Fixed words, no model. A step that the rules do not know is "together", never "the child". A pan stays hot and meat stays raw in the steps that follow, until the text says otherwise.
- Three samples of the 9,858 real steps were read by eye. The first showed raw pork and an onion in butter given to a child of 3: these cases are now tests. Words can still be missing, so the page asks the adult to decide.
- The age stays on the screen. It is not sent, nor kept.
- **Before the site opens to the public, a person who is competent in child safety must read these rules and the texts of the page again.** They were written without such a reading.

## The school of gestures (F56)

- 22 gestures, with their texts in English and French beside the code and their drawings in the site. No photo, no video, nothing to load from elsewhere.
- Words with two meanings are left out ("reduce the heat", "fold the dough in three"). Each gesture is marked once in a step.
- The words follow the language of the recipe, and the explanation follows the language of the reader.

## The family book (F57)

- One book for each person, 60 recipes at most, on A5 pages: two of them make an A4 sheet, and most printers know how to make a booklet.
- What may be printed: your recipes, even before publication, those of your home, those of the site, and those whose license allows copies. The recipe or the photo of another cook without a license is refused, because the site has the right to show it and not to give it away.
- Authors, licenses, addresses and changes are printed on the last page. A translation is used when a reader already asked for it, and it is announced. Printing never starts a paid work.
- The notes of the journal are private. The page says that anyone who holds the book reads them, and one box takes them out. At most the last six for each recipe.
- A program can fill the book through MCP. It cannot take anything out, change your words, or print: the file holds private notes.
- The PDF is made again each time and is not stored.

## What a phone really shows

- The frame of the site clips what goes past the edge, so the width of the page never told that something was cut. The browser tests now measure each control and each text ([fits.ts](../../frontend/tests/e2e/fits.ts)). This found a cut button on the capsules, the postcards, the duels and the dinners, and three photo fields that were too wide. All are repaired.
