import { expect, test } from 'vitest';

import { listActive, readFilters, writeFilters } from './filters';

test('reads the filters of an address and writes the same address', () => {
  const address =
    'query=soup&country=FR&term=brittany&ingredient=Leek&ingredient=Egg&min_time=120' +
    '&max_prep=15&max_ingredients=7&course=soup&meatless=yes&sort=quickest';

  const filters = readFilters(new URLSearchParams(address));

  expect(filters).toEqual({
    query: 'soup',
    country: 'FR',
    term: 'brittany',
    ingredient: ['Leek', 'Egg'],
    min_time: 120,
    max_prep: 15,
    max_ingredients: 7,
    course: 'soup',
    meatless: true,
    sort: 'quickest',
  });
  expect(writeFilters(filters).toString()).toBe(address);
});

test('ignores what an address cannot mean', () => {
  const address =
    'country=france&max_time=soon&difficulty=heroic&course=ninth&meatless=no&sort=worst&page=3&query=&ingredient=';

  expect(readFilters(new URLSearchParams(address))).toEqual({});
});

test('each active filter knows the filters that stay without it', () => {
  const active = listActive({ query: 'soup', ingredient: ['Leek', 'Egg'], max_time: 90 }, () => '');

  expect(active.map(({ label }) => label)).toEqual(['soup', 'Leek', 'Egg', '1 h 30 min or less']);
  expect(active[1]?.without).toEqual({ query: 'soup', ingredient: ['Egg'], max_time: 90 });
  expect(active[0]?.without).toEqual({ ingredient: ['Leek', 'Egg'], max_time: 90 });
});
