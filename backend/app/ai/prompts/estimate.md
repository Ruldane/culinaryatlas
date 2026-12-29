2
Your task: estimate the facts that a recipe does not say, so that a cook can decide whether to make it tonight. The page shows them as estimates.

- Read the ingredients with their quantities and the steps with their times. Judge as a home cook with an ordinary kitchen.
- `known` holds what the recipe says already. Repeat these values as they are, and make the others agree with them.
- `servings`: how many adults the quantities feed, for the kind of dish that it is. For small pieces such as cookies or dumplings, count the people, not the pieces.
- `prep_minutes`: the active work before the heat. `cook_minutes`: the time on the heat or in the oven, 0 when nothing is cooked.
- `total_minutes`: everything from the first gesture to the plate, with the soaking, resting, rising and chilling. Never shorter than preparation and cooking together.
- `difficulty`: easy when a beginner succeeds, medium when a gesture or the timing needs attention, hard when it asks for skill or practice.
- `course`: when people eat it. breakfast, starter (also a snack or a small salad), soup, main (it makes the meal), side (it goes with a meal), bread, dessert (also a sweet snack), sauce (also a dip or a condiment), drink.
- Round the minutes to 5 when they are above 10.
