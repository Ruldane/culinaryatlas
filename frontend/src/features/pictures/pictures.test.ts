import { expect, test } from 'vitest';

import { actionOf } from './actions';
import { moodOf, pictureOf, picturesOf } from './pictureOf';

test.each([
  ['chicken thighs', 'poultry'],
  ['chicken stock', 'liquid'],
  ['coconut milk', 'coconut'],
  ['black pepper', 'spice'],
  ['red bell pepper', 'pepper'],
  ['peanut butter', 'nut'],
  ['rice flour', 'wheat'],
  ['olive oil', 'oil'],
  ['green beans', 'bean'],
  ['fresh coriander', 'herb'],
  ['gousses d’ail', 'garlic'],
  ['œufs', 'egg'],
  ['courgettes', 'cucumber'],
  ['butternut squash', 'carrot'],
  ['sweet potatoes', 'potato'],
  ['pomegranate seeds', undefined],
  ['ground beef', 'meat'],
  ['ginger', undefined],
  ['butter beans', 'bean'],
  ['buttermilk', 'milk'],
  ['oyster sauce', 'oil'],
])('%s is drawn as %s', (name, food) => {
  expect(pictureOf(name)).toBe(food);
});

test('a food without a drawing has none, rather than a wrong one', () => {
  expect(pictureOf('xanthan')).toBeUndefined();
});

test('around the plate, each drawing comes once and water never', () => {
  expect(picturesOf(['water', 'onion', 'shallot', 'salt', 'tomato'], 5)).toEqual([
    'onion',
    'tomato',
  ]);
});

test('the first foods give the dish its color', () => {
  expect(moodOf(['salmon', 'lemon', 'butter'])).toBe('sea');
  expect(moodOf(['tomatoes', 'chili', 'basil'])).toBe('tomato');
  expect(moodOf([])).toBe('saffron');
});

test.each([
  ['Chop the onion, then fry it.', 'knife'],
  ['Bake until golden.', 'oven'],
  ['Cover and simmer.', 'pot'],
  ['Faites mijoter une heure.', 'pot'],
  ['Leave the dough to rest.', 'clock'],
  ['Taste.', 'spoon'],
  ['Soften the onions in the oil.', 'pan'],
])('%s shows %s', (instruction, action) => {
  expect(actionOf(instruction)).toBe(action);
});
