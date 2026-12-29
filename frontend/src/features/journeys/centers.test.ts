import { expect, test } from 'vitest';

import type { World } from '@/features/atlas/shapes';

import { drawRoad, findCenter } from './centers';

const world = {
  height: 1853,
  countries: {
    // A small island far away, then the mainland.
    FR: 'M100 900l10 0 0 10-10 0zM1900 400l100 0 0 100-100 0z',
    JP: 'M3600 500l100 0 0 100-100 0z',
    US: 'M400 500l200 0 0 100-200 0z',
  },
  dots: { MT: [2050, 560] },
} as unknown as World;

test('the center of a country is in its largest piece', () => {
  expect(findCenter(world, 'FR')).toEqual([1950, 450]);
  expect(findCenter(world, 'MT')).toEqual([2050, 560]);
  expect(findCenter(world, 'XX')).toBeUndefined();
});

test('the road leaves by the east and comes back by the west', () => {
  expect(drawRoad(world, ['FR', 'XX', 'JP', 'US'])).toBe(
    'M1950 450L3650 550L4000 550M0 550L500 550',
  );
});
