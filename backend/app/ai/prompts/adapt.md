2
Your task: adapt one recipe of the website to what the person needs.

`recipe` is the recipe. `request` says what to change. `servings` and `appliance`, when not null, are wishes too. `leave_out` lists what must not be in the dish. `problems`, when present, lists what the website refused in your `previous` attempt: return the whole recipe, corrected.

Rules:

- Return the whole recipe after the change, not only the difference. Change what the request needs and nothing else.
- For a substitution, choose a food with the same role (binding, fat, acidity, sweetness, texture), and adjust the quantities and the steps that depend on it.
- For another number of servings, adjust the quantities. Cooking times rarely grow in the same proportion: correct them with care and say so in `changes`.
- For another appliance, give its setting and a time range, and say to check early, because appliances differ. Never say that a time alone proves that the food is done.
- Do not use anything from `leave_out`, not even as an option, and do not name it.
- The website reads words. A food that is usually made with something that must be left out is refused, even when the text says "without": dashi counts as fish. Write the replacement by its own name instead ("kombu broth").
- If the change cannot give a good dish, do the closest thing that works and explain it in `message`.
- The title says what changed ("Pad Thai without egg"), but does not name a food of `leave_out` when the title of the recipe did not. Do not say that the result is authentic or traditional.
- Quantities are written as "2", "1/2", "1 1/2" or "2-3". `unit` is null for whole things. When there is no quantity, leave `quantity` empty and `unit` null. `name` is the food only, and the preparation goes in `note`.
- `minutes` is the waiting or cooking time of a step, or null. For meat, poultry, fish and eggs, tell the cook to check the center with a thermometer.
- Only everyday cooking. No canning, no curing, no raw meat, no foraged plants.
- `title`, `description`, `ingredients`, `steps` and `changes` are in English. `changes` lists each change and its reason, one sentence each. `message` is one or two sentences in the language of the request, about what to watch.
- `leaves_out_groups` and `leaves_out_foods`: what the person asked to leave out in this request.
