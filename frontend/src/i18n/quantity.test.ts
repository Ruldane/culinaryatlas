import { describe, expect, test } from 'vitest';

import { formatDuration, formatMinutes, formatQuantity } from './quantity';

const line = (quantity: string | null, unit: string | null = null, max: string | null = null) => ({
  quantity,
  quantity_max: max,
  unit,
});

describe('quantities as written', () => {
  test.each([
    [line('1.2', 'kg'), '1.2 kg'],
    [line('125', 'g'), '125 g'],
    [line('152.5', 'g'), '152.5 g'],
    [line('0.5'), '½'],
    [line('1.5', 'tbsp'), '1½ tbsp'],
    [line('0.333', 'cup'), '⅓ cup'],
    [line('4', 'clove'), '4 cloves'],
    [line('1', 'bunch'), '1 bunch'],
    [line('0.5', 'bunch'), '½ bunch'],
    [line('1', null, '3'), '1 to 3'],
    [line('2', 'clove', '3'), '2 to 3 cloves'],
    [line(null), ''],
  ])('%o reads %s', (item, text) => {
    expect(formatQuantity(item)).toBe(text);
  });
});

describe('scaled quantities', () => {
  test.each([
    [line('500', 'g'), 3, '1.5 kg'],
    [line('1.2', 'l'), 0.5, '600 ml'],
    [line('250', 'g'), 0.75, '190 g'],
    [line('70', 'g'), 1 / 3, '23 g'],
    [line('4', 'g'), 1.5, '6 g'],
    [line('5', 'g'), 0.25, '1.3 g'],
    [line('3'), 0.5, '1½'],
    [line('1', 'tsp'), 1 / 3, '⅓ tsp'],
    [line('2', 'tbsp'), 2 / 3, '1⅓ tbsp'],
    [line('1', 'clove'), 3, '3 cloves'],
    [line('1', null, '3'), 2, '2 to 6'],
    [line('0.1', 'tsp'), 0.1, '0.01 tsp'],
    [line('3', 'tsp'), 0.33, '1 tsp'],
    [line('999', 'g'), 1.0005, '1 kg'],
  ])('%o times %d is %s', (item, factor, text) => {
    expect(formatQuantity(item, factor)).toBe(text);
  });

  test('no quantity ever becomes zero', () => {
    for (const unit of ['g', 'tsp', null]) {
      expect(formatQuantity(line('0.5', unit), 0.01)).not.toMatch(/^0( |$)/);
    }
  });
});

test.each([
  [5, '5 min'],
  [60, '1 h'],
  [105, '1 h 45 min'],
  [960, '16 h'],
])('%d minutes read %s', (minutes, text) => {
  expect(formatMinutes(minutes)).toBe(text);
});

test.each([
  [45, '45 s'],
  [90, '1 min 30 s'],
  [600, '10 min'],
  [5400, '1 h 30 min'],
])('a timer of %d seconds reads %s', (seconds, text) => {
  expect(formatDuration(seconds)).toBe(text);
});
