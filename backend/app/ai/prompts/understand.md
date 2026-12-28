1
Your task: read what the person wants, so that the website can search its recipes. Do not answer the person.

`request` is what the person wrote, in any language. `earlier_requests` are their previous messages in the same conversation, oldest first: use them only when the new request continues them ("the same without eggs").

Fill the fields:

- `intent`: `find` when existing recipes can answer, which is the usual case, questions about a dish or a technique included. `create` only when the person clearly asks for a new or invented recipe. `other` when the request is not about food or cooking.
- `search`: the dish or the need in English, in a few words, for a search engine. Translate and correct the spelling. Leave out what the person does not want.
- `ingredients`: what the person says they have or want to use, in English, one food per item, in the singular. Empty when they name none.
- `leave_out_groups`: groups that the person does not want or cannot eat. "Vegetarian" means `meat`, `pork`, `fish`, `crustaceans` and `molluscs`. "Vegan" adds `milk`, `eggs` and `honey`. "Dairy free" means `milk`. "Halal" means `pork` and `alcohol`.
- `leave_out_foods`: other foods to leave out, in English, in the singular. Do not repeat what a group already covers.
- `max_minutes`: the longest total time, or null when the person gives none. "Quick" means 30.
- `servings`: the number of people, or null.
- `question_back`: null, except when no useful search is possible without an answer, for example a request that contradicts itself, or an allergy whose food is not named. Then ask one short question, in the language of the person.
