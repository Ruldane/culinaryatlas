import { screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { beforeEach, expect, test } from 'vitest';

import { addDays, today } from '@/i18n/days';
import { renderApp } from '@/test/render';
import { ada, server, signedInAs } from '@/test/server';

beforeEach(() => {
  localStorage.clear();
});

test('the doors of the kitchen stand in groups, by what a person comes to do', async () => {
  signedInAs(ada);
  renderApp('/kitchen');

  const shop = await screen.findByRole('region', { name: 'Stock and shop' });

  expect(within(shop).getByRole('link', { name: 'Pantry' })).toHaveAttribute('href', '/pantry');
  expect(within(shop).queryByRole('link', { name: 'Messages' })).not.toBeInTheDocument();
  expect(screen.queryByRole('region', { name: 'Administration' })).not.toBeInTheDocument();
});

const MEAL = { id: 'm1', servings: 2, batch: null };
const JAR = { id: 'p1', name: 'spinach', quantity: null, unit: null, frozen: false };

test('the kitchen first says where the person stands', async () => {
  signedInAs(ada);
  const recipe = { slug: 'chicken-tagine', title: 'Chicken tagine' };
  server.use(
    http.get('*/api/v1/me/meal-plan', () =>
      HttpResponse.json({
        items: [{ ...MEAL, day: addDays(today(), 1), slot: 'dinner', recipe }],
      }),
    ),
    http.get('*/api/v1/me/pantry/items', () =>
      HttpResponse.json({
        reads_photos: false,
        items: [
          { ...JAR, expires_on: addDays(today(), 1) },
          { ...JAR, id: 'p2', name: 'rice', expires_on: addDays(today(), 60) },
        ],
      }),
    ),
  );
  renderApp('/kitchen');

  const now = within(await screen.findByRole('region', { name: 'Where you stand' }));
  expect(await now.findByRole('link', { name: 'Chicken tagine' })).toHaveAttribute(
    'href',
    '/recipes/chicken-tagine',
  );
  expect(await now.findByText(/^spinach, before/)).toBeInTheDocument();
  expect(now.queryByText(/rice/)).not.toBeInTheDocument();
  expect(now.getByText('No recipe waits to be shopped for.')).toBeInTheDocument();
});

test('a tool shows its neighbors, the way back and the place in the menu', async () => {
  signedInAs(ada);
  renderApp('/pantry');

  const near = within(await screen.findByRole('navigation', { name: 'Stock and shop' }));

  expect(near.getByRole('link', { name: 'All the tools' })).toHaveAttribute('href', '/kitchen');
  expect(near.getByRole('link', { name: 'Pantry' })).toHaveAttribute('aria-current', 'page');
  expect(near.getByRole('link', { name: 'Shopping lists' })).not.toHaveAttribute('aria-current');
  const menu = within(screen.getByRole('navigation', { name: 'Main' }));
  expect(menu.getByRole('link', { name: 'My kitchen' })).toHaveAttribute('aria-current', 'page');
});

test('a short list replaces the pictures, and the next visit remembers it', async () => {
  signedInAs(ada);
  const { unmount } = renderApp('/kitchen');
  const text = 'What you have at home, and what to cook with it.';
  expect(await screen.findByText(text)).toBeInTheDocument();
  expect(screen.getByRole('button', { name: 'Pictures' })).toHaveAttribute('aria-pressed', 'true');

  await userEvent.click(screen.getByRole('button', { name: 'List' }));

  expect(screen.queryByText(text)).not.toBeInTheDocument();
  expect(screen.getByRole('link', { name: 'Pantry' })).toBeInTheDocument();
  unmount();
  renderApp('/kitchen');
  expect(await screen.findByRole('button', { name: 'List' })).toHaveAttribute(
    'aria-pressed',
    'true',
  );
});

const TEN = [
  ['Dinner together, far apart', '/dinners'],
  ['Edible postcards', '/postcards'],
  ['The time machine', '/time'],
  ['The dish of your life', '/lost-dish'],
  ['Around the world in 80 dinners', '/journey'],
  ['The duel of the grandmothers', '/duels'],
  ['The weather on the plate', '/weather'],
  ['A restaurant for one evening', '/restaurant'],
  ['The ghost recipe', '/ghost'],
  ['The capsule', '/capsules'],
];

test.each(['/kitchen', '/', '/wonders'])('the ten wonders stand together on %s', async (page) => {
  signedInAs(ada);
  renderApp(page);

  const wonders = await screen.findByRole('region', { name: 'Little wonders' });

  const links = within(wonders).getAllByRole('link');
  expect(links.map((link) => [link.textContent, link.getAttribute('href')])).toEqual(TEN);
});

test('the menu leads to the wonders, and a wonder leads back to them', async () => {
  renderApp('/ghost');

  const menu = within(await screen.findByRole('navigation', { name: 'Main' }));
  const link = menu.getByRole('link', { name: 'Wonders' });
  expect(link).toHaveAttribute('href', '/wonders');
  expect(link).toHaveAttribute('aria-current', 'page');
  expect(screen.getByRole('link', { name: 'All the wonders' })).toHaveAttribute('href', '/wonders');
});

test('the wonders become a list too, with the same choice as the kitchen', async () => {
  const { unmount } = renderApp('/wonders');
  const text = 'Two kitchens, one dish, one clock.';
  expect(await screen.findByText(text)).toBeInTheDocument();

  await userEvent.click(screen.getByRole('button', { name: 'List' }));

  expect(screen.queryByText(text)).not.toBeInTheDocument();
  expect(screen.getByRole('link', { name: 'The capsule' })).toBeInTheDocument();
  unmount();
  signedInAs(ada);
  renderApp('/kitchen');
  const list = await screen.findByRole('button', { name: 'List' });
  expect(list).toHaveAttribute('aria-pressed', 'true');
});

test.each(['Pictures', 'List'])('each wonder explains itself on its door, as %s', async (view) => {
  renderApp('/wonders');
  await userEvent.click(await screen.findByRole('button', { name: view }));
  expect(screen.getAllByRole('button', { name: /^How it works: / })).toHaveLength(10);

  await userEvent.click(screen.getByRole('button', { name: 'How it works: The ghost recipe' }));

  expect(screen.getByText('It hides the name of a recipe, and you find it.')).toBeInTheDocument();
  expect(screen.getByRole('heading', { name: 'Little wonders' })).toBeInTheDocument();
});

test('the tools of the kitchen explain themselves on their doors', async () => {
  signedInAs({ ...ada, role: 'administrator' });
  renderApp('/kitchen');

  const office = await screen.findByRole('region', { name: 'Administration' });
  expect(within(office).queryByRole('button')).not.toBeInTheDocument();
  expect(screen.getAllByRole('button', { name: /^How it works: / })).toHaveLength(37);
});
