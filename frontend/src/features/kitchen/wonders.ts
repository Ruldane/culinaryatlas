import { t } from '@/i18n';

import type { Room } from './Rooms';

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
