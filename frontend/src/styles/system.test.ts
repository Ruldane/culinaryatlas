import { expect, test } from 'vitest';

const sheets = import.meta.glob<string>('/src/**/*.module.css', {
  eager: true,
  query: '?raw',
  import: 'default',
});

// The drawings mix their own paints: a sky, a cloth, the field behind a dish.
const DRAWINGS = ['WelcomeScene', 'RecipeHero', 'Window'];

function findIn(pattern: RegExp, allowed: readonly string[] = []): string[] {
  return Object.entries(sheets)
    .filter(([path]) => !allowed.some((name) => path.endsWith(`/${name}.module.css`)))
    .flatMap(([path, css]) => [...css.matchAll(pattern)].map(([found]) => `${path}: ${found}`));
}

test('the style sheets are read, so the rules below check something', () => {
  expect(Object.keys(sheets).length).toBeGreaterThan(50);
});

test('a color comes from tokens.css', () => {
  expect(findIn(/#[0-9a-f]{3,8}\b(?=[^{}]*;)/gi, DRAWINGS)).toEqual([]);
});

test('the frame of a page and its title come from Page and PageHeader', () => {
  expect(findIn(/\.page\s*(>\s*)?h1\b/g)).toEqual([]);
});

test('what stands above what comes from the layers of tokens.css', () => {
  expect(findIn(/z-index:\s*[1-9]\d*/g)).toEqual([]);
});
