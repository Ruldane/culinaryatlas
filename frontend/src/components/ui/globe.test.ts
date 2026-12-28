import { expect, test } from 'vitest';

import { meridian, parallel } from './globe';

const RADIUS = 100;
const distance = ([x, y]: readonly [number, number]) => Math.hypot(x, y);

test.each([-60, -20, 0, 40, 60])('the parallel at %d° runs from edge to edge', (latitude) => {
  const points = parallel(latitude, RADIUS);

  expect(distance(points.at(0) ?? [0, 0])).toBeCloseTo(RADIUS, 1);
  expect(distance(points.at(-1) ?? [0, 0])).toBeCloseTo(RADIUS, 1);
});

test('every meridian starts at the same visible pole and ends on the edge', () => {
  const lines = [-60, 0, 60].map((longitude) => meridian(longitude, RADIUS));

  const poles = lines.map((line) => line.at(0) ?? [0, 0]);
  for (const [x, y] of poles) {
    expect(x).toBeCloseTo(0);
    expect(y).toBeCloseTo(poles[0]?.[1] ?? 0);
  }
  for (const line of lines) expect(distance(line.at(-1) ?? [0, 0])).toBeCloseTo(RADIUS, 1);
});

test('no line leaves the globe', () => {
  const points = [...parallel(20, RADIUS), ...meridian(75, RADIUS)];

  expect(Math.max(...points.map(distance))).toBeLessThanOrEqual(RADIUS + 0.001);
});
