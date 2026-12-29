import { expect, test } from 'vitest';

import { shareIn, writeYear } from './years';

test('a country fills up as its foods arrive', () => {
  const italy = { code: 'IT', recipe_count: 4, waits_until: [1548, 1600] };

  expect([1000, 1548, 1599, 1600].map((year) => shareIn(italy, year))).toEqual([
    0.5, 0.75, 0.75, 1,
  ]);
  expect(shareIn({ code: 'XX', recipe_count: 0, waits_until: [] }, 1500)).toBe(0);
});

test('a date is never written as more exact than its source', () => {
  expect(writeYear({ year: 1548, precision: 'year' })).toBe('1548');
  expect(writeYear({ year: 1550, precision: 'decade' })).toBe('about 1550');
  expect(writeYear({ year: 1650, precision: 'century' })).toBe('between 1600 and 1699');
});
