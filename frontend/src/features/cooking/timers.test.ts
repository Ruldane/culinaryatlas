import { expect, test } from 'vitest';

import { changeTimers, type Timers, timeLeft } from './timers';

const start = 1_000_000;

function run(...actions: [Parameters<typeof changeTimers>[1]['type'], number][]): Timers {
  return actions.reduce<Timers>(
    (timers, [type, now]) => changeTimers(timers, { type, step: 2, seconds: 60, now }),
    {},
  );
}

test('counts down from the clock, not from ticks', () => {
  const timers = run(['start', start]);

  expect(timeLeft(timers[2], start)).toBe(60);
  expect(timeLeft(timers[2], start + 1)).toBe(60);
  expect(timeLeft(timers[2], start + 59_001)).toBe(1);
  // The phone slept for an hour: the timer is over, and does not go below zero.
  expect(timeLeft(timers[2], start + 3_600_000)).toBe(0);
});

test('a pause keeps the time that is left', () => {
  const paused = run(['start', start], ['pause', start + 20_000]);
  expect(timeLeft(paused[2], start + 500_000)).toBe(40);

  const resumed = changeTimers(paused, {
    type: 'start',
    step: 2,
    seconds: 60,
    now: start + 500_000,
  });
  expect(timeLeft(resumed[2], start + 510_000)).toBe(30);
});

test('a reset removes the timer and leaves the others', () => {
  const two = changeTimers(run(['start', start]), {
    type: 'start',
    step: 5,
    seconds: 10,
    now: start,
  });

  expect(
    Object.keys(changeTimers(two, { type: 'reset', step: 2, seconds: 60, now: start })),
  ).toEqual(['5']);
});

test('a pause after the end changes nothing', () => {
  const timers = run(['start', start], ['pause', start + 90_000]);

  expect(timeLeft(timers[2], start + 90_000)).toBe(0);
});
