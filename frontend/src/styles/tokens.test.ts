import { expect, test } from 'vitest';

import button from '../components/ui/Button.module.css?raw';

import css from './tokens.css?raw';

function luminance(token: string): number {
  const hex = new RegExp(`--(?:color|paint)-${token}:\\s*#([0-9a-f]{6})`, 'i').exec(css)?.[1];
  if (!hex) throw new Error(`No color token named ${token}`);
  const [red = 0, green = 0, blue = 0] = [0, 2, 4].map((start) => {
    const channel = parseInt(hex.slice(start, start + 2), 16) / 255;
    return channel <= 0.04045 ? channel / 12.92 : ((channel + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * red + 0.7152 * green + 0.0722 * blue;
}

function contrast(first: string, second: string): number {
  const [light = 0, dark = 0] = [luminance(first), luminance(second)].sort((a, b) => b - a);
  return (light + 0.05) / (dark + 0.05);
}

// WCAG AA: 4.5 for text, 3 for the outline of a control.
test.each([
  ['ink', 'background', 4.5],
  ['ink', 'surface', 4.5],
  ['ink', 'warm', 4.5],
  ['ink', 'tint', 4.5],
  ['ink', 'sun', 4.5],
  // The colors of the parts of the kitchen, and of the wonders.
  ['ink', 'sprout', 4.5],
  ['ink', 'lemon', 4.5],
  ['ink', 'rose', 4.5],
  ['ink', 'sea', 4.5],
  ['ink', 'toast', 4.5],
  ['ink', 'border', 4.5],
  ['muted', 'background', 4.5],
  ['muted', 'surface', 4.5],
  ['muted', 'tint', 4.5],
  ['muted', 'sun', 4.5],
  ['accent', 'background', 4.5],
  ['accent', 'surface', 4.5],
  ['accent', 'tint', 4.5],
  ['accent', 'sun', 4.5],
  ['background', 'ink', 4.5],
  ['control-border', 'background', 3],
  ['control-border', 'surface', 3],
])('%s on %s has a contrast of at least %d', (foreground, background, minimum) => {
  expect(contrast(foreground, background)).toBeGreaterThanOrEqual(minimum);
});

test('the words of a button never fade, so their contrast holds at every moment', () => {
  const transitions = [...button.matchAll(/transition:([^;]+);/g)].map(([, value]) => value);

  expect(transitions).not.toHaveLength(0);
  expect(transitions.join()).not.toMatch(/opacity|all/);
});
