import type { Food } from '@/features/pictures/foods';
import { t } from '@/i18n';

export type Room = readonly [path: string, name: string, text: string, drawing: Food];

/** The kitchen by what a person comes to do. Never more than six doors behind one word. */
export const GROUPS = [
  {
    name: 'plan',
    rooms: [
      ['/plan', t('kitchen.plan'), t('kitchen.plan.text'), 'rice'],
      ['/batch', t('kitchen.batch'), t('kitchen.batch.text'), 'noodles'],
      ['/reminders', t('kitchen.reminders'), t('kitchen.reminders.text'), 'milk'],
      ['/vote', t('kitchen.vote'), t('kitchen.vote.text'), 'chili'],
      ['/waste', t('kitchen.waste'), t('kitchen.waste.text'), 'banana'],
    ],
  },
  {
    name: 'shop',
    rooms: [
      ['/pantry', t('kitchen.pantry'), t('kitchen.pantry.text'), 'honey'],
      ['/shopping', t('kitchen.shopping'), t('kitchen.shopping.text'), 'carrot'],
      ['/basket', t('kitchen.basket'), t('kitchen.basket.text'), 'greens'],
      ['/receipt', t('kitchen.receipt'), t('kitchen.receipt.text'), 'oil'],
      ['/next-buys', t('kitchen.nextBuys'), t('kitchen.nextBuys.text'), 'lemon'],
    ],
  },
  {
    name: 'cook',
    rooms: [
      ['/match', t('kitchen.match'), t('kitchen.match.text'), 'tomato'],
      ['/discover', t('kitchen.discover'), t('kitchen.discover.text'), 'pepper'],
      ['/assistant', t('kitchen.assistant'), t('kitchen.assistant.text'), 'mushroom'],
      ['/table', t('kitchen.table'), t('kitchen.table.text'), 'shrimp'],
      ['/school', t('kitchen.school'), t('kitchen.school.text'), 'egg'],
      ['/little-chefs', t('kitchen.littleChefs'), t('kitchen.littleChefs.text'), 'cocoa'],
    ],
  },
  {
    name: 'book',
    rooms: [
      ['/saved', t('kitchen.saved'), t('kitchen.saved.text'), 'fruit'],
      ['/studio', t('kitchen.studio'), t('kitchen.studio.text'), 'wheat'],
      ['/family', t('kitchen.family'), t('kitchen.family.text'), 'onion'],
      ['/book', t('kitchen.book'), t('kitchen.book.text'), 'corn'],
      ['/journal', t('kitchen.journal'), t('kitchen.journal.text'), 'fish'],
      ['/passport', t('kitchen.passport'), t('kitchen.passport.text'), 'coconut'],
    ],
  },
  {
    name: 'people',
    rooms: [
      ['/our-home', t('kitchen.home'), t('kitchen.home.text'), 'bread'],
      ['/preferences', t('kitchen.preferences'), t('kitchen.preferences.text'), 'salt'],
      ['/feed', t('kitchen.feed'), t('kitchen.feed.text'), 'cheese'],
      ['/messages', t('kitchen.messages'), t('kitchen.messages.text'), 'garlic'],
      ['/pocket', t('kitchen.pocket'), t('kitchen.pocket.text'), 'shell'],
    ],
  },
] as const satisfies readonly { name: string; rooms: readonly Room[] }[];

/** The ten little wonders, together wherever they are shown. */
export const WONDERS = [
  ['/dinners', t('kitchen.dinners'), t('kitchen.dinners.text'), 'noodles'],
  ['/postcards', t('kitchen.postcards'), t('kitchen.postcards.text'), 'fruit'],
  ['/time', t('kitchen.time'), t('kitchen.time.text'), 'tomato'],
  ['/lost-dish', t('kitchen.memories'), t('kitchen.memories.text'), 'mushroom'],
  ['/journey', t('kitchen.journey'), t('kitchen.journey.text'), 'coconut'],
  ['/duels', t('kitchen.duels'), t('kitchen.duels.text'), 'eggplant'],
  ['/weather', t('kitchen.weather'), t('kitchen.weather.text'), 'lemon'],
  ['/restaurant', t('kitchen.suppers'), t('kitchen.suppers.text'), 'shrimp'],
  ['/ghost', t('kitchen.ghosts'), t('kitchen.ghosts.text'), 'milk'],
  ['/capsules', t('kitchen.capsules'), t('kitchen.capsules.text'), 'honey'],
] as const satisfies readonly Room[];

export const OFFICE = [
  ['/admin/reviews', t('kitchen.reviews'), t('kitchen.reviews.text'), 'fish'],
  ['/admin/moderation', t('kitchen.moderation'), t('kitchen.moderation.text'), 'onion'],
  ['/admin/imports', t('kitchen.imports'), t('kitchen.imports.text'), 'corn'],
  ['/admin/invitations', t('kitchen.invitations'), t('kitchen.invitations.text'), 'cocoa'],
  ['/admin/status', t('kitchen.status'), t('kitchen.status.text'), 'oil'],
  ['/admin/design', t('kitchen.design'), t('kitchen.design.text'), 'pepper'],
] as const satisfies readonly Room[];

export type GroupName = (typeof GROUPS)[number]['name'];
/** Each part of the site has its color, on its door and on its pages. */
export type Tone = GroupName | 'wonders' | 'office';

export interface Place {
  tone: Tone;
  /** The doors beside this one. */
  rooms: readonly Room[];
  room: Room;
}

const PLACES: readonly { tone: Tone; rooms: readonly Room[] }[] = [
  ...GROUPS.map(({ name, rooms }) => ({ tone: name, rooms })),
  { tone: 'wonders', rooms: WONDERS },
  { tone: 'office', rooms: OFFICE },
];

/** Where an address stands. `/shopping/42` is still in the shopping lists. */
export function placeAt(pathname: string): Place | undefined {
  for (const { tone, rooms } of PLACES) {
    const room = rooms.find(([path]) => pathname === path || pathname.startsWith(`${path}/`));
    if (room) return { tone, rooms, room };
  }
  return undefined;
}
