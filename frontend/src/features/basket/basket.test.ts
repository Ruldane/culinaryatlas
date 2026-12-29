import { afterEach, expect, test } from 'vitest';

import { changeServings, MOST_RECIPES, pushToBasket, readBasket, takeOut } from './basket';

afterEach(() => {
  localStorage.clear();
});

const tagine = { slug: 'tagine', title: 'Tagine', servings: 4 };

test('the same recipe pushed twice stays once, with the last servings', () => {
  pushToBasket(tagine);
  pushToBasket({ ...tagine, servings: 6 });

  expect(readBasket()).toEqual([{ ...tagine, servings: 6 }]);
});

test('servings change and a recipe can be taken out', () => {
  pushToBasket(tagine);
  pushToBasket({ slug: 'soup', title: 'Soup', servings: null });
  changeServings('tagine', 2);
  takeOut('soup');

  expect(readBasket()).toEqual([{ ...tagine, servings: 2 }]);
});

test('a full basket says no', () => {
  for (let count = 0; count < MOST_RECIPES; count += 1) {
    pushToBasket({ ...tagine, slug: `dish-${String(count)}` });
  }

  expect(pushToBasket(tagine)).toBe(false);
  expect(readBasket()).toHaveLength(MOST_RECIPES);
});

test('what does not look like a basket is left aside', () => {
  localStorage.setItem('basket', '[{"slug":1},{"slug":"a","title":"A","servings":2}]');
  expect(readBasket()).toEqual([{ slug: 'a', title: 'A', servings: 2 }]);

  localStorage.setItem('basket', 'not a list');
  expect(readBasket()).toEqual([]);
});
