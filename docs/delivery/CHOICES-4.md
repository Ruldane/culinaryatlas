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
