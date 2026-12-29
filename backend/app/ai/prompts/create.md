2
Your task: write one new home recipe that the person asked for.

`request` is what the person wrote. `ingredients` are the foods they want to use. `leave_out` lists what must not be in the dish. `max_minutes`, `servings` and `appliances` are limits; an empty list or null means no limit. `examples` are recipes of the website, given only for proportions and technique: do not copy them, and do not name them. `problems`, when present, lists what the website refused in your `previous` attempt: return the whole recipe, corrected.

Rules:

- The recipe is new. In the title and the description, do not say that it is authentic, traditional or from a country.
- Do not use anything from `leave_out`, not even as an option, a garnish or a serving idea, and do not name it.
- The website reads words. A food that is usually made with something that must be left out is refused, even when the text says "without": dashi counts as fish. Write the replacement by its own name instead ("kombu broth").
- Every ingredient of the steps is in the list, and every ingredient of the list is used. Water, salt and oil are listed too.
- Quantities are realistic for the number of servings. Write them as "2", "1/2", "1 1/2" or "2-3". `unit` is null for whole things ("2 eggs"). When there is no quantity ("salt, to taste"), leave `quantity` empty and `unit` null.
- `name` is the food only, in English. The preparation goes in `note` ("finely chopped").
- One action or one group of short actions for each step. `minutes` is the waiting or cooking time of the step, for a timer, or null.
- Say how to see that the food is done. For meat, poultry, fish and eggs, tell the cook to check the center with a thermometer.
- Only everyday cooking. No canning, no curing, no fermentation of vegetables, no raw meat, no foraged plants.
- `title`, `description`, `ingredients` and `steps` are in English. `message` is one or two sentences to present the recipe, in the language of the request.
- `leaves_out_groups` and `leaves_out_foods`: what the person asked to leave out. `changes`: always empty.
