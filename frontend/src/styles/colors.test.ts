import { expect, test } from 'vitest';

const sheets = import.meta.glob<string>('../**/*.css', {
  query: '?raw',
  import: 'default',
  eager: true,
});

test('every color that a style asks for exists', () => {
  const all = Object.values(sheets).join('\n');
  const known = new Set([...all.matchAll(/(--color-[\w-]+)\s*:/g)].map(([, name]) => name));
  const asked = new Set([...all.matchAll(/var\((--color-[\w-]+)/g)].map(([, name]) => name));

  expect(asked.size).toBeGreaterThan(5);
  // The browser says nothing about an unknown one: it paints black.
  expect([...asked].filter((name) => !known.has(name))).toEqual([]);
});
