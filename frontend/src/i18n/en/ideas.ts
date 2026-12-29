/** Texts about the ideas: waste, next purchase, table, timeline, cousins. */
export const ideas = {
  'kitchen.waste': 'Nothing wasted',
  'kitchen.waste.text': 'Dinners for the week that use what expires first.',
  'kitchen.nextBuys': 'One thing to buy',
  'kitchen.nextBuys.text': 'The single purchase that opens the most recipes.',
  'kitchen.table': 'A table for everyone',
  'kitchen.table.text': 'Say what each guest does not eat, and find dishes for all.',

  'waste.title': 'Nothing wasted',
  'waste.text': 'Your pantry has dates. Here are dinners that use the most urgent food first.',
  'waste.empty': 'Nothing in your pantry expires in the next ten days.',
  'waste.empty.pantry': 'Add dates in the pantry',
  'waste.saves': 'Saves {names}',
  'waste.by': '{name} (until {date})',
  'waste.left': 'No recipe found for: {names}. Cook or freeze it soon.',
  'waste.plan': 'Put these dinners in my week',
  'waste.plan.question': 'Add {count} dinners to the plan?',
  'waste.plan.yes': 'Add them',
  'waste.planned': 'Done: these dinners are in your week.',
  'waste.planned.see': 'See the week',

  'nextBuys.title': 'One thing to buy',
  'nextBuys.text': 'What you have already cooks {ready}. One more thing would open these.',
  'nextBuys.empty':
    'No single purchase opens a new recipe. Add more to your pantry, then come back.',
  'nextBuys.opens': 'opens {recipes}',

  'table.title': 'A table for everyone',
  'table.text':
    'Add each guest with what they do not eat. The names stay on this page: only the foods are sent, and nothing is kept.',
  'table.guest': 'Guest {number}',
  'table.name': 'Name',
  'table.groups': 'Does not eat',
  'table.foods': 'Other foods',
  'table.foods.hint': 'Separate them with commas.',
  'table.add': 'Add a guest',
  'table.remove': 'Remove {name}',
  'table.submit': 'Find dishes for all',
  'table.suits': 'Everyone can eat',
  'table.suits.none': 'No dish of the atlas suits everyone. Look at the ones that almost do.',
  'table.almost': 'Almost: one change',
  'table.conflict': 'For {name}, change {foods}',
  'table.unchecked': 'Check by yourself: {names}.',
  'table.warning':
    'The atlas reads the names of ingredients, not labels. With an allergy, read every package.',

  'timeline.title': 'Everything hot at once',
  'timeline.text': 'One plan for all the dishes, counted back from the moment you sit down.',
  'timeline.none': 'Put at least one recipe in your basket, then come back.',
  'timeline.toBasket': 'Go to the basket',
  'timeline.serve': 'Dinner at',
  'timeline.start': 'Start at {time}. It takes {duration}.',
  'timeline.now': 'Serve everything',
  'timeline.hands': 'Your hands',
  'timeline.alone': 'It cooks alone',
  'timeline.estimated': 'about {duration}',
  'timeline.note':
    'Times marked “about” are not in the recipes: they are guesses. Read each recipe once before you start.',

  'cousins.title': 'Cousins around the world',
  'cousins.text': 'Other kitchens, the same idea.',
  'cousins.shared': 'Shares {names}',
} as const;
