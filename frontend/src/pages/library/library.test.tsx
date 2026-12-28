import { screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { expect, test } from 'vitest';

import type { KeptState } from '@/lib/api';
import { tagine, tagineSummary } from '@/test/recipes';
import { renderApp } from '@/test/render';
import { ada, refusal, server, signedInAs } from '@/test/server';

function openRecipe(kept: KeptState = { favorite: false, collections: [] }) {
  signedInAs(ada);
  let state = kept;
  server.use(
    http.get('*/api/v1/recipes/:slug', () => HttpResponse.json(tagine)),
    http.get('*/api/v1/me/kept/:slug', () => HttpResponse.json(state)),
    http.put('*/api/v1/me/favorites/:slug', () => {
      state = { ...state, favorite: true };
      return new HttpResponse(null, { status: 204 });
    }),
    http.post('*/api/v1/me/collections', async ({ request }) => {
      const { name } = (await request.json()) as { name: string };
      state = { ...state, collections: [{ id: 'c1', name, contains: false }] };
      return HttpResponse.json({ id: 'c1', name, recipe_count: 0 }, { status: 201 });
    }),
    http.put('*/api/v1/me/collections/c1/recipes/:slug', () => {
      state = {
        ...state,
        collections: state.collections.map((item) => ({ ...item, contains: true })),
      };
      return new HttpResponse(null, { status: 204 });
    }),
  );
  renderApp('/recipes/chicken-tagine');
}

test('a visitor is invited to sign in', async () => {
  server.use(http.get('*/api/v1/recipes/:slug', () => HttpResponse.json(tagine)));
  renderApp('/recipes/chicken-tagine');

  expect(await screen.findByRole('link', { name: 'Sign in to keep this recipe' })).toHaveAttribute(
    'href',
    '/sign-in',
  );
});

test('a recipe becomes a favorite', async () => {
  openRecipe();
  const button = await screen.findByRole('button', { name: 'Favorite' });
  expect(button).toHaveAttribute('aria-pressed', 'false');

  await userEvent.click(button);

  expect(button).toHaveAttribute('aria-pressed', 'true');
});

test('a favorite that the server refuses is taken back', async () => {
  openRecipe();
  server.use(http.put('*/api/v1/me/favorites/:slug', () => refusal(500, 'internal_error')));
  const button = await screen.findByRole('button', { name: 'Favorite' });

  await userEvent.click(button);

  expect(await screen.findByRole('alert')).toHaveTextContent('Something went wrong on our side');
  expect(button).toHaveAttribute('aria-pressed', 'false');
});

test('a new collection receives the recipe', async () => {
  openRecipe();
  await userEvent.click(await screen.findByText('Collections'));
  await userEvent.type(screen.getByLabelText('Name of the collection'), 'Winter');

  await userEvent.click(screen.getByRole('button', { name: 'Create and add' }));

  expect(await screen.findByRole('checkbox', { name: 'Winter' })).toBeChecked();
});

test('the saved page shows favorites and collections', async () => {
  signedInAs(ada);
  server.use(
    http.get('*/api/v1/me/favorites', () =>
      HttpResponse.json({ items: [tagineSummary], next_cursor: null }),
    ),
    http.get('*/api/v1/me/collections', () =>
      HttpResponse.json({ items: [{ id: 'c1', name: 'Winter', recipe_count: 1 }] }),
    ),
  );
  renderApp('/kitchen');
  await userEvent.click(await screen.findByRole('link', { name: 'Saved recipes' }));

  const favorites = within(await screen.findByRole('region', { name: 'Favorites' }));
  expect(await favorites.findByRole('link', { name: 'Chicken tagine' })).toBeInTheDocument();
  expect(await screen.findByRole('link', { name: 'Winter' })).toHaveAttribute('href', '/saved/c1');
});

test('a recipe is taken out of a collection, then the collection is deleted', async () => {
  signedInAs(ada);
  let items = [tagineSummary];
  let deleted = false;
  server.use(
    http.get('*/api/v1/me/collections/c1', () =>
      HttpResponse.json({ id: 'c1', name: 'Winter', items, next_cursor: null }),
    ),
    http.delete('*/api/v1/me/collections/c1/recipes/chicken-tagine', () => {
      items = [];
      return new HttpResponse(null, { status: 204 });
    }),
    http.delete('*/api/v1/me/collections/c1', () => {
      deleted = true;
      return new HttpResponse(null, { status: 204 });
    }),
    http.get('*/api/v1/me/favorites', () => HttpResponse.json({ items: [], next_cursor: null })),
    http.get('*/api/v1/me/collections', () => HttpResponse.json({ items: [] })),
  );
  renderApp('/saved/c1');

  const takeOut = await screen.findByRole('button', { name: /Take Chicken tagine out/ });
  await userEvent.click(takeOut);
  expect(await screen.findByText('This collection is empty.')).toBeInTheDocument();
  await userEvent.click(screen.getByText('Rename or delete'));
  await userEvent.click(screen.getByRole('button', { name: 'Delete this collection' }));
  expect(deleted).toBe(false);
  await userEvent.click(screen.getByRole('button', { name: 'Delete the collection' }));

  expect(await screen.findByText('No favorite yet.', { exact: false })).toBeInTheDocument();
  expect(deleted).toBe(true);
});
