import { expect, test } from 'vitest';

/** Every layer, from the one that knows nothing to the one that knows everything. */
const LAYERS = ['lib', 'i18n', 'components', 'features', 'pages', 'app'];

const sources = import.meta.glob<string>(
  ['/src/**/*.{ts,tsx}', '!/src/**/*.test.{ts,tsx}', '!/src/lib/api/generated/**', '!/src/test/**'],
  { query: '?raw', import: 'default', eager: true },
);

interface Import {
  file: string;
  from: string[];
  to: string[];
}

/** Read every import of our own code, as the folders of both ends. */
function readImports(): Import[] {
  return Object.entries(sources).flatMap(([path, source]) => {
    const file = path.replace('/src/', '');
    const from = file.split('/').slice(0, -1);
    const targets = [...source.matchAll(/(?:from|import)\s*\(?'(@\/|\.{1,2}\/)([^']+)'/g)];
    return targets.map(([, start = '', rest = '']) => {
      const base = start === '@/' ? [] : start === '../' ? from.slice(0, -1) : from;
      return { file, from, to: [...base, ...rest.split('/')] };
    });
  });
}

const imports = readImports();
const layerOf = ([layer = '']: string[]) => LAYERS.indexOf(layer);
const describeImport = ({ file, to }: Import) => `${file} asks ${to.join('/')}`;

test('the imports are read, so the rules below check something', () => {
  expect(imports.length).toBeGreaterThan(500);
});

test('a layer never asks a layer above it', () => {
  const wrong = imports.filter(
    ({ from, to }) => layerOf(from) !== -1 && layerOf(to) > layerOf(from),
  );
  expect(wrong.map(describeImport)).toEqual([]);
});

test('a page never borrows from the pages of another section', () => {
  const wrong = imports.filter(
    ({ from, to }) =>
      from[0] === 'pages' && to[0] === 'pages' && from.length > 1 && from[1] !== to[1],
  );
  expect(wrong.map(describeImport)).toEqual([]);
});

test('the features depend on each other one way only', () => {
  const needs = new Map<string, Set<string>>();
  for (const { from, to } of imports) {
    const [here = '', there = ''] = [from[1], to[1]];
    if (from[0] !== 'features' || to[0] !== 'features' || here === there) continue;
    needs.set(here, (needs.get(here) ?? new Set()).add(there));
  }
  const reaches = (start: string, goal: string, seen = new Set<string>()): boolean =>
    [...(needs.get(start) ?? [])].some((next) => {
      if (next === goal) return true;
      if (seen.has(next)) return false;
      seen.add(next);
      return reaches(next, goal, seen);
    });

  expect([...needs.keys()].filter((feature) => reaches(feature, feature))).toEqual([]);
});
