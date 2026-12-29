import { screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { afterEach, beforeEach, expect, test, vi } from 'vitest';

import type { Basket, BasketAnswer } from '@/lib/api';
import { tagine } from '@/test/recipes';
import { renderApp } from '@/test/render';
import { ada, server, signedInAs } from '@/test/server';

const answer: BasketAnswer = {
  dishes: [{ slug: 'chicken-tagine', title: 'Chicken tagine', servings: 4 }],
  lines: [
    { ...line('preserved lemon', '1', null), aisle: 'produce' },
    { ...line('chicken thighs', '1.2', 'kg'), aisle: 'meat' },
    { ...line('salt', null, null), aisle: 'spices', at_home: 'staple' },
  ],
  gone: [],
};

function line(name: string, quantity: string | null, unit: string | null) {
  return { name, quantity, unit, sources: ['Chicken tagine'], at_home: null };
}

let orders: Basket[] = [];

beforeEach(() => {
  orders = [];
  server.use(
    http.get('*/api/v1/recipes/:slug', () => HttpResponse.json(tagine)),
    http.post('*/api/v1/basket', async ({ request }) => {
      orders.push((await request.json()) as Basket);
      return HttpResponse.json(answer);
    }),
  );
});
afterEach(() => {
  localStorage.clear();
});

test('a recipe pushed for six people fills the basket', async () => {
  renderApp('/recipes/chicken-tagine?servings=6');

  await userEvent.click(await screen.findByRole('button', { name: 'Push to basket' }));
  expect(screen.getByText(/In your basket, for 6/)).toBeInTheDocument();
  await userEvent.click(screen.getByRole('link', { name: /Basket.*recipes inside: 1/ }));

  const produce = await screen.findByRole('region', { name: 'Fruit and vegetables' });
  expect(within(produce).getByText('preserved lemon')).toBeInTheDocument();
  const home = screen.getByRole('region', { name: 'Probably at home' });
  expect(within(home).getByText('salt')).toBeInTheDocument();
  expect(orders.at(-1)?.recipes).toEqual([{ slug: 'chicken-tagine', servings: 6 }]);
});

test('from a list, a recipe comes for the people it was written for', async () => {
  renderApp('/recipes');
  await userEvent.click(
    await screen.findByRole('button', { name: 'Push Chicken tagine to the basket' }),
  );
  await userEvent.click(screen.getByRole('link', { name: /Basket.*recipes inside: 1/ }));

  const people = await screen.findByRole('group', { name: 'People for Chicken tagine' });
  await userEvent.click(within(people).getByRole('button', { name: /more/i }));

  await waitFor(() => {
    expect(orders.at(-1)?.recipes).toEqual([{ slug: 'chicken-tagine', servings: 5 }]);
  });
});

test('the list becomes a PDF for this order', async () => {
  localStorage.setItem('basket', '[{"slug":"chicken-tagine","title":"Tagine","servings":4}]');
  const click = vi.spyOn(HTMLAnchorElement.prototype, 'click').mockImplementation(() => undefined);
  URL.createObjectURL = vi.fn(() => 'blob:list');
  let printed: unknown;
  server.use(
    http.post('*/api/v1/basket/pdf', async ({ request }) => {
      printed = [await request.json(), new URL(request.url).searchParams.get('language')];
      return new HttpResponse('%PDF', { headers: { 'content-type': 'application/pdf' } });
    }),
  );
  renderApp('/basket');

  await userEvent.click(await screen.findByRole('button', { name: 'Download the list as a PDF' }));

  expect(await screen.findByText(/Your list is ready/)).toBeInTheDocument();
  expect(printed).toEqual([orders.at(-1), 'en']);
  expect(click).toHaveBeenCalledOnce();
  expect((click.mock.instances[0] as HTMLAnchorElement).download).toMatch(/^shopping-.*\.pdf$/);
});

test('someone signed in keeps the basket as a shopping list', async () => {
  signedInAs(ada);
  localStorage.setItem('basket', '[{"slug":"chicken-tagine","title":"Tagine","servings":4}]');
  const list = { id: 'l1', name: 'Friday', created_at: '2026-01-02T10:00:00Z', items: [] };
  let kept: unknown;
  server.use(
    http.post('*/api/v1/me/shopping-lists/from-basket', async ({ request }) => {
      kept = await request.json();
      return HttpResponse.json(list, { status: 201 });
    }),
    http.get('*/api/v1/me/shopping-lists/l1', () => HttpResponse.json(list)),
  );
  renderApp('/basket');

  await userEvent.click(await screen.findByLabelText('Leave out what my pantry has'));
  await userEvent.click(await screen.findByText('Keep it as a list to tick on my phone'));
  const name = screen.getByLabelText('Name of the list');
  await userEvent.clear(name);
  await userEvent.type(name, 'Friday');
  await userEvent.click(screen.getByRole('button', { name: 'Keep the list' }));

  expect(await screen.findByRole('heading', { name: 'Friday' })).toBeInTheDocument();
  expect(kept).toMatchObject({ name: 'Friday', use_pantry: false });
});

test('a recipe can be taken out, and an empty basket leads to the recipes', async () => {
  localStorage.setItem('basket', '[{"slug":"chicken-tagine","title":"Tagine","servings":4}]');
  renderApp('/basket');

  await userEvent.click(await screen.findByRole('button', { name: 'Take out: Tagine' }));

  expect(await screen.findByRole('link', { name: 'Find a recipe' })).toBeInTheDocument();
});
