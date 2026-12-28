import { afterEach, expect, test, vi } from 'vitest';

import { subjects as english, texts as en } from './en';
import { texts as fr } from './fr';

afterEach(() => {
  localStorage.clear();
  vi.resetModules();
});

const valuesIn = (text: string) => [...text.matchAll(/\{\w+\}/g)].map(String).sort();

test('no text is written twice under the same key', () => {
  const keys = english.flatMap((subject) => Object.keys(subject));

  expect(keys.filter((key, index) => keys.indexOf(key) !== index)).toEqual([]);
});

test('French has every text, with the same values', () => {
  expect(Object.keys(fr).sort()).toEqual(Object.keys(en).sort());
  for (const [key, text] of Object.entries(en)) {
    const translated = fr[key as keyof typeof en];
    expect(translated.trim(), key).not.toBe('');
    expect(valuesIn(translated), key).toEqual(valuesIn(text));
  }
});

test('the chosen language changes texts, numbers, dates and countries', async () => {
  localStorage.setItem('language', 'fr');
  vi.resetModules();
  const french = await import('.');
  await french.loadTexts();

  expect(document.documentElement.lang).toBe('fr');
  expect(french.t('nav.recipes')).toBe('Recettes');
  expect(french.t('match.leftOut', { names: 'lait' })).toBe('Écarté\u00a0: lait.');
  expect(french.formatNumber(1.5)).toBe('1,5');
  expect(french.nameCountry({ code: 'MA', name: 'Morocco' })).toBe('Maroc');
  expect(french.nameContinent('North America')).toBe('Amérique du Nord');
  expect(french.joinNames(['œufs', 'lait'])).toBe('œufs et lait');
});

test('an unknown choice falls back to English', async () => {
  localStorage.setItem('language', 'xx');
  vi.resetModules();
  const { language, t } = await import('.');

  expect([language, t('nav.recipes')]).toEqual(['en', 'Recipes']);
});
