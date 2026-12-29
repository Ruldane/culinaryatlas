/** The tools of the kitchen that explain themselves, and where each one is. */
export const TOOLS = {
  assistant: '/assistant',
  match: '/match',
  discover: '/discover',
  table: '/table',
  pantry: '/pantry',
  shopping: '/shopping',
  plan: '/plan',
  waste: '/waste',
  nextBuys: '/next-buys',
  saved: '/saved',
  family: '/family',
  journal: '/journal',
  passport: '/passport',
  studio: '/studio',
  feed: '/feed',
  messages: '/messages',
  dinners: '/dinners',
  postcards: '/postcards',
  time: '/time',
  memories: '/lost-dish',
  journey: '/journey',
  duels: '/duels',
  weather: '/weather',
  preferences: '/preferences',
} as const;

export type Tool = keyof typeof TOOLS;
