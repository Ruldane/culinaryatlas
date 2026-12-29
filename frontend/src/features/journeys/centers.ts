import type { World } from '@/features/atlas/shapes';

type Point = [x: number, y: number];

/** The middle of the largest piece of a country: French Guiana does not pull France away. */
export function findCenter(world: World, code: string): Point | undefined {
  const path = world.countries[code];
  if (!path) return world.dots[code];
  let best: { area: number; point: Point } | undefined;
  for (const piece of path.split('M').filter(Boolean)) {
    const numbers = (piece.match(/-?\d+/g) ?? []).map(Number);
    let [x = 0, y = 0] = numbers;
    let [left, right, top, bottom] = [x, x, y, y];
    for (let at = 2; at + 1 < numbers.length; at += 2) {
      x += numbers[at] ?? 0;
      y += numbers[at + 1] ?? 0;
      left = Math.min(left, x);
      right = Math.max(right, x);
      top = Math.min(top, y);
      bottom = Math.max(bottom, y);
    }
    const area = (right - left) * (bottom - top);
    if (!best || area > best.area) {
      best = { area, point: [(left + right) / 2, (top + bottom) / 2] };
    }
  }
  return best?.point;
}

/** The road through these countries. It leaves the map on one side and comes back on the other. */
export function drawRoad(world: World, codes: readonly string[]): string {
  const width = 4000;
  let road = '';
  let before: Point | undefined;
  for (const code of codes) {
    const here = findCenter(world, code);
    if (!here) continue;
    const [x, y] = here.map(Math.round) as Point;
    if (!before) road = `M${String(x)} ${String(y)}`;
    else if (Math.abs(x - before[0]) < width / 2) road += `L${String(x)} ${String(y)}`;
    else {
      const [out, back] = x < before[0] ? [width, 0] : [0, width];
      const middle = String(Math.round((y + before[1]) / 2));
      road += `L${String(out)} ${middle}M${String(back)} ${middle}L${String(x)} ${String(y)}`;
    }
    before = [x, y];
  }
  return road;
}
