import { expect, test } from 'vitest';

import type { DraftContent } from '@/lib/api';

import { EMPTY_LINE, EMPTY_STEP, toContent, toForm } from './draftForm';

const content: DraftContent = {
  title: 'Lentils',
  description: 'A pot.',
  servings: 4,
  prep_minutes: null,
  cook_minutes: 30,
  total_minutes: null,
  difficulty: 'easy',
  course: 'soup',
  countries: ['FR'],
  terms: [{ kind: 'specialty', name: 'Stew', country: null }],
  ingredients: [{ quantity: '1 1/2', unit: 'cup', name: 'lentils', note: '', section: '' }],
  steps: [
    { instruction: 'Simmer.', duration_seconds: 90 },
    { instruction: 'Serve.', duration_seconds: null },
  ],
  photo: null,
};

test('what is read is what was written', () => {
  expect(toContent(toForm(content))).toEqual(content);
  expect(toForm(content).steps[0]).toEqual({ instruction: 'Simmer.', minutes: '1.5' });
});

test('an empty draft opens with one line to write on, and saves none', () => {
  const values = toForm({});

  expect(values.ingredients).toEqual([EMPTY_LINE]);
  expect(values.steps).toEqual([EMPTY_STEP]);
  expect(toContent(values)).toMatchObject({ ingredients: [], steps: [], servings: null });
});

test('a word in a box of numbers is left out', () => {
  const values = { ...toForm(content), servings: 'many', cook_minutes: '0', prep_minutes: '12,4' };

  expect(toContent(values)).toMatchObject({ servings: null, cook_minutes: null, prep_minutes: 12 });
});
