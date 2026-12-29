import { expect, test } from 'vitest';

import type { TimedStep } from '@/lib/api';

import { dueStep, writeCountdown } from './clock';

const step = (starts_before: number): TimedStep => ({
  dish: 0,
  step: 1,
  instruction: 'Stir.',
  starts_before,
  seconds: 60,
  hands: true,
  estimated: false,
});

test('a countdown is short, and never negative', () => {
  expect([3909, 247, 5, -20].map(writeCountdown)).toEqual(['1:05:09', '4:07', '0:05', '0:00']);
});

test('a step is due at its hour, one after the other', () => {
  const steps = [step(600), step(300)];

  expect(dueStep(601, steps, 0)).toBeNull();
  expect(dueStep(600, steps, 0)).toBe(0);
  expect(dueStep(600, steps, 1)).toBeNull();
  expect(dueStep(10, steps, 2)).toBeNull();
});
