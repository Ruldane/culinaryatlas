/** Texts of the assistant, and the warnings that go with its answers. */
export const assistant = {
  'nav.assistant': 'Ask',
  'kitchen.assistant': 'Ask the atlas',
  'kitchen.assistant.text': 'Describe what you want in your own words, or adapt a recipe.',
  'home.assistant': 'Or ask in your own words',

  'assistant.title': 'Ask the atlas',
  'assistant.intro':
    'Say what you have, what you feel like or how much time there is. The answers come from the recipes of the atlas. Ask for a new recipe to have one written.',
  'assistant.off':
    'The part that writes answers is not open to you yet. We show the closest recipes instead.',
  'assistant.question': 'What would you like to cook?',
  'assistant.question.hint':
    'For example: something warm with lentils, without milk, in 30 minutes. In any language.',
  'assistant.submit': 'Ask',
  'assistant.threads': 'Your conversations',
  'assistant.new': 'Start a new conversation',
  'assistant.more': 'Ask something else',
  'assistant.more.hint': 'For example: the same without eggs.',
  'assistant.delete': 'Delete this conversation',
  'assistant.delete.question': 'Delete this conversation for good? Saved recipes stay.',
  'assistant.delete.confirm': 'Delete it',
  'assistant.missing': 'This conversation is not here',
  'assistant.missing.text': 'It was deleted, or it belongs to someone else.',

  'assistant.stage.waiting': 'Your question is waiting its turn.',
  'assistant.stage.understanding': 'Reading your question.',
  'assistant.stage.searching': 'Looking through the recipes.',
  'assistant.stage.writing': 'Writing. This can take a minute.',
  'assistant.stage.checking': 'Checking the result.',
  'assistant.stop': 'Stop',
  'assistant.canceled': 'You stopped this request.',

  'assistant.nothing': 'The atlas has nothing for this. Try other words, or fewer conditions.',
  'assistant.neighbors':
    'These recipes are close to your question. They may not be what you asked.',
  'assistant.byAi': 'Written by an AI from the recipes shown. It can be wrong.',
  'assistant.changes': 'What changed',
  'assistant.save': 'Save in my studio',
  'assistant.saved': 'Saved in your studio. Only you can see it.',
  'assistant.open': 'Open the draft',

  'assistant.adapt': 'Adapt this recipe',
  'assistant.adapt.title': 'Adapt {title}',
  'assistant.adapt.intro':
    'An AI writes a new version for you. The original stays as it is, and is named in the credits.',
  'assistant.adapt.off': 'The part that writes recipes is not open to you yet.',
  'assistant.adapt.question': 'What should change?',
  'assistant.adapt.hint': 'For example: without eggs, or milder for children.',
  'assistant.adapt.back': 'Back to the recipe',
  'assistant.servings': 'For how many people',
  'assistant.appliance': 'Cook it with',
  'assistant.same': 'Same as the recipe',
  'field.question.invalid': 'Write 2 to 1,000 characters.',

  'assistant.reason.model_off': 'Here are the closest recipes. No AI wrote this answer.',
  'assistant.reason.model_unavailable':
    'The AI does not answer now. Try again in a few minutes. Any recipe shown here comes from our search.',
  'assistant.reason.model_refused':
    'The AI declined this request. Any recipe shown here comes from our search.',
  'assistant.reason.model_invalid':
    'The AI gave an answer that we could not use. Any recipe shown here comes from our search.',
  'assistant.reason.budget_spent':
    'The AI has done all it can for today. Come back tomorrow. Any recipe shown here comes from our search.',
  'assistant.reason.recipe_refused':
    'The recipe that the AI wrote did not respect your conditions or our rules, so we do not show it.',
  'assistant.reason.recipe_gone': 'This recipe is no longer in the atlas.',
  'assistant.reason.interrupted': 'Something stopped this request. Ask again.',
  'assistant.reason.other_topic': 'This page only knows about food and cooking.',
  'assistant.reason.unsafe_topic':
    'We do not write recipes for this technique: a small mistake can make people very ill. Use a tested recipe from a food safety authority.',

  'assistant.safety': 'Good to know',
  'assistant.note.poultry': 'Poultry is done at 74 °C (165 °F) in the thickest part.',
  'assistant.note.ground_meat': 'Ground meat is done at 71 °C (160 °F) in the center.',
  'assistant.note.whole_meat':
    'Steaks, chops and roasts are safe from 63 °C (145 °F) in the center, after 3 minutes of rest.',
  'assistant.note.fish': 'Fish is done at 63 °C (145 °F), or when it is opaque and flakes easily.',
  'assistant.note.eggs': 'Cook eggs until the yolk is firm, and egg dishes to 71 °C (160 °F).',
  'assistant.note.appliance':
    'Machines differ. Treat the time as a guess, check early, and do not fill the machine beyond its limit.',
  'assistant.note.allergens':
    'With an allergy, read every label. We only read the names of the ingredients, and we cannot see traces.',
  'assistant.note.vulnerable':
    'Babies, pregnant people, older people and people who are ill need more care with raw, runny or undercooked food. Ask a health professional what to avoid.',
  'assistant.note.health':
    'This is not medical advice. For an allergy or a diet for your health, ask a health professional.',

  'recipe.adaptedFrom': 'Adapted from',
  'problem.assistant_busy': 'Wait for the current answer, or stop it.',
  'problem.assistant_off': 'The part that writes recipes is not open to you yet.',
  'problem.too_many_threads': 'Delete a conversation before you start another one.',
  'problem.no_recipe': 'This answer holds no recipe.',
} as const;
