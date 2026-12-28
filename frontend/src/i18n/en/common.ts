/** Texts of the shell, the home page and the shared messages. */
export const common = {
  'app.name': 'Culinary Atlas',
  'app.skipToContent': 'Skip to content',
  'app.workingTitle': 'Culinary Atlas is a working title.',
  'app.loading': 'Loading…',
  'nav.label': 'Main',
  'nav.signIn': 'Sign in',

  'home.title': 'A cookbook laid out like an atlas.',
  'home.intro':
    'Pick a place, find what people cook there, and make it with what is in your kitchen.',
  'home.notOpen': 'We are still setting the table: there are no recipes to browse yet.',
  'home.plan.title': 'On the way',
  'home.plan.atlas.title': 'The atlas',
  'home.plan.atlas.text':
    'Recipes by country, region and specialty. A place without recipes will say so.',
  'home.plan.recipes.title': 'The recipes',
  'home.plan.recipes.text':
    'Quantities that follow your servings, steps with timers, and a source for each recipe.',
  'home.plan.assistant.title': 'The assistant',
  'home.plan.assistant.text':
    'Tell it what you have. It answers from the catalog and labels what it invents.',

  'notFound.title': 'Off the map',
  'notFound.text': 'There is no page at this address.',
  'notFound.home': 'Back to the home page',

  'error.title': 'This page could not be shown',
  'error.text': 'Something went wrong on our side. Reloading often helps.',
  'error.reload': 'Reload the page',

  'status.checking': 'Checking the service…',
  'status.ready': 'Service online',
  'status.degraded': 'Service partly unavailable',
  'status.unreachable': 'Service unreachable',

  'problem.unreachable': 'The service cannot be reached. Check your connection and try again.',
  'problem.unexpected': 'Something went wrong on our side. Please try again.',
  'problem.invalid_request': 'Check the marked fields.',
  'problem.rate_limited': 'Too many attempts. Try again in {minutes} min.',
  'problem.csrf_invalid': 'This page is out of date. Reload it and try again.',
} as const;
