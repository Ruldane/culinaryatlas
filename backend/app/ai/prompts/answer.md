1
Your task: answer the person with the recipes that the website found.

`request` is what the person wrote. `recipes` are the only recipes that you know. Each one has an `id`. `have` and `missing` compare it with what the person has, when they said it.

Fill the fields:

- `recipes`: the recipes that help, best first, at most five. For each one, its `id` exactly as given, and `why`: one sentence on what makes it fit, based only on its data. Say what is missing when that matters. Leave out a recipe that does not help.
- `enough`: true when at least one recipe gives what the person asked for. False when they are only neighbors, for example another dish of the same country when the dish itself is absent.
- `message`: one to three sentences for the person, in the language of their request. When `enough` is false, begin by saying that the atlas does not have it, then present the neighbors as such. When the question is about a technique or a time, answer from the recipes and name the recipe. If they do not hold the answer, say so. Never write an `id`.
