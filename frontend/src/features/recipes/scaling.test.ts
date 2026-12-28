import { expect, test } from 'vitest';

import { readScale, writeScale } from './scaling';

const address = (text: string) => new URLSearchParams(text);

test.each([
  ['', 4, { servings: 4, factor: 1 }],
  ['servings=6', 4, { servings: 6, factor: 1.5 }],
  ['servings=1', 4, { servings: 1, factor: 0.25 }],
  ['scale=2', null, { servings: null, factor: 2 }],
  ['', null, { servings: null, factor: 1 }],
])('reads "%s" for a recipe that serves %s', (text, servings, expected) => {
  expect(readScale(address(text), servings)).toEqual(expected);
});

test.each([
  ['servings=0', 4],
  ['servings=-2', 4],
  ['servings=2.5', 4],
  ['servings=1000', 4],
  ['servings=many', 4],
  ['scale=2', 4],
  ['servings=8', null],
  ['scale=7', null],
])('keeps the recipe as written for "%s"', (text, servings) => {
  expect(readScale(address(text), servings).factor).toBe(1);
});

test('the address of the recipe as written stays short', () => {
  expect(writeScale({ servings: 4, factor: 1 }).toString()).toBe('');
  expect(writeScale({ servings: 6, factor: 1.5 }).toString()).toBe('servings=6');
  expect(writeScale({ servings: null, factor: 0.5 }).toString()).toBe('scale=0.5');
});
