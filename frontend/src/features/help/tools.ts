/** The tools of the kitchen that explain themselves, and where each one is. */
export const TOOLS = {
  assistant: '/assistant',
  match: '/match',
  discover: '/discover',
  table: '/table',
  home: '/our-home',
  vote: '/vote',
  pantry: '/pantry',
  basket: '/basket',
  shopping: '/shopping',
  receipt: '/receipt',
  plan: '/plan',
  batch: '/batch',
  'little-chefs': '/little-chefs',
  school: '/school',
  book: '/book',
  reminders: '/reminders',
  pocket: '/pocket',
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
  suppers: '/restaurant',
  ghosts: '/ghost',
  capsules: '/capsules',
  preferences: '/preferences',
} as const;

export type Tool = keyof typeof TOOLS;

/** The little wonders: unusual enough to explain themselves the first time. */
const WONDERS: readonly Tool[] = [
  ...(['dinners', 'postcards', 'time', 'memories', 'journey'] as const),
  ...(['duels', 'weather', 'suppers', 'ghosts', 'capsules'] as const),
];

export function isWonder(tool: Tool): boolean {
  return WONDERS.includes(tool);
}

const BY_PATH = new Map(
  (Object.entries(TOOLS) as [Tool, string][]).map(([tool, path]) => [path, tool]),
);

/** The tool behind a door, if it has something to explain. */
export function toolAt(path: string): Tool | undefined {
  return BY_PATH.get(path);
}
