import { screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { beforeEach, expect, test } from 'vitest';

import { renderApp } from '@/test/render';
import { ada, signedInAs } from '@/test/server';

beforeEach(() => {
  localStorage.clear();
});

test('the doors of the kitchen stand in groups', async () => {
  signedInAs(ada);
  renderApp('/kitchen');

  const home = await screen.findByRole('region', { name: 'At home' });

  expect(within(home).getByRole('link', { name: 'Pantry' })).toHaveAttribute('href', '/pantry');
  expect(within(home).queryByRole('link', { name: 'Messages' })).not.toBeInTheDocument();
  expect(screen.queryByRole('region', { name: 'Administration' })).not.toBeInTheDocument();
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

test('the wonders come first in the kitchen, and the menu leads to them', async () => {
  signedInAs(ada);
  renderApp('/kitchen');
  await screen.findByRole('region', { name: 'Little wonders' });

  expect(screen.getAllByRole('region')[0]).toHaveAccessibleName('Little wonders');
  const menu = screen.getByRole('navigation', { name: 'Main' });
  expect(within(menu).getByRole('link', { name: 'Wonders' })).toHaveAttribute('href', '/wonders');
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
  expect(screen.getAllByRole('button', { name: /^How it works: / })).toHaveLength(32);
});
