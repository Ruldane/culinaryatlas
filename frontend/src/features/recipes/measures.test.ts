import { expect, test } from 'vitest';

import { tagine } from '@/test/recipes';

import { hasOtherMeasures, toMetric } from './measures';

const [line] = tagine.ingredients;
if (!line) throw new Error('the recipe has no ingredient');

function convert(quantity: string, unit: string, quantity_max: string | null = null) {
  const recipe = { ...tagine, ingredients: [{ ...line, quantity, unit, quantity_max }] };
  const [converted] = toMetric(recipe as typeof tagine).ingredients;
  return [converted?.quantity, converted?.quantity_max, converted?.unit];
}

test.each([
  ['1', 'cup', '240', 'ml'],
  ['0.25', 'cup', '60', 'ml'],
  ['8', 'oz', '225', 'g'],
  ['2', 'lb', '905', 'g'],
  ['0.01', 'oz', '1', 'g'],
  ['2', 'tbsp', '2', 'tbsp'],
  ['200', 'g', '200', 'g'],
])('%s %s becomes %s %s', (quantity, unit, expected, metric) => {
  expect(convert(quantity, unit)).toEqual([expected, null, metric]);
});

test('both ends of a range are converted', () => {
  expect(convert('1', 'lb', '2')).toEqual(['455', '905', 'g']);
});

function convertStep(instruction: string) {
  return toMetric({ ...tagine, steps: [{ instruction, duration_seconds: null }] }).steps[0]
    ?.instruction;
}

test('Celsius is added after Fahrenheit, once', () => {
  expect(convertStep('Bake at 350 °F.')).toBe('Bake at 350 °F (175 °C).');
  expect(convertStep('Heat to 400°F, then 325 degrees F.')).toBe(
    'Heat to 400°F (205 °C), then 325 degrees F (165 °C).',
  );
  expect(convertStep('Bake at 180 °C (350 °F).')).toBe('Bake at 180 °C (350 °F).');
  // The temperatures of food safety keep their exact values.
  expect(convertStep('Until 160 °F, or 165 °F.')).toBe('Until 160 °F (71 °C), or 165 °F (74 °C).');
  expect(convertStep('Use 100 figs.')).toBe('Use 100 figs.');
});

test('the choice is only offered when something would change', () => {
  expect(hasOtherMeasures(tagine)).toBe(false);
  expect(hasOtherMeasures({ ...tagine, ingredients: [{ ...line, unit: 'cup' }] })).toBe(true);
});
