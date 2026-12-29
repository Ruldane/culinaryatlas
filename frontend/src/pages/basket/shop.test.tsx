import { screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { afterEach, beforeEach, expect, test, vi } from 'vitest';

import type { BasketAnswer, Estimate, PriceSearch, ShopItem } from '@/lib/api';
import { renderApp } from '@/test/render';
import { ada, server, signedInAs } from '@/test/server';

const market: ShopItem = {
  id: 'shop-1',
  name: 'Corner Market',
  place: 'Lyon',
  country: 'FR',
  currency: 'EUR',
};

const line = (name: string, quantity: string, unit: string | null) => ({
  ...{ name, quantity, unit, sources: ['Pancakes'], at_home: null },
  aisle: 'pantry' as const,
});

const answer: BasketAnswer = {
  dishes: [{ slug: 'pancakes', title: 'Pancakes', servings: 4 }],
  // One food in two lines has one price.
  lines: [line('flour', '400', 'g'), line('flour', '2', 'tbsp'), line('eggs', '6', null)],
  gone: [],
};

const estimate: Estimate = {
  shop: market,
  total: '1.2',
  used: '0.48',
  foods: [
    {
      ...{ name: 'flour', needed: '400 g + 2 tbsp', packs: 1, cost: '1.2', used: '0.48' },
      rough: true,
      price: {
        ...{ id: 'price-1', product: 'Wheat flour', price: '1.2', quantity: '1', unit: 'kg' },
        ...{ loose: false, basis: 'other', source: 'https://www.shop.example/flour' },
        ...{ found_by: 'assistant', found_on: '2026-10-01T10:00:00Z', old: true },
      },
    },
  ],
  missing: [{ name: 'eggs', needed: '6' }],
};

let shops: ShopItem[];

beforeEach(() => {
  shops = [market];
  localStorage.setItem('basket', '[{"slug":"pancakes","title":"Pancakes","servings":4}]');
  signedInAs(ada);
  server.use(
    http.post('*/api/v1/basket', () => HttpResponse.json(answer)),
    http.get('*/api/v1/me/shops', () => HttpResponse.json({ items: shops, can_search: true })),
    http.post('*/api/v1/me/shops/shop-1/estimate', () => HttpResponse.json(estimate)),
  );
});
afterEach(() => {
  localStorage.clear();
});

async function choose() {
  await userEvent.selectOptions(await screen.findByLabelText('Where you shop'), 'shop-1');
  return screen.findByRole('region', { name: 'What it will cost' });
}

test('a shop gives an approximate total, and says what it does not count', async () => {
  renderApp('/basket');

  const bill = await choose();

  expect(await within(bill).findByText('About €1.20')).toBeInTheDocument();
  expect(within(bill).getByText(/The dishes use about €0.48/)).toBeInTheDocument();
  expect(within(bill).getByText(/an estimate, not the price at the till/)).toBeInTheDocument();
  expect(within(bill).getByText(/Not counted.*eggs/)).toBeInTheDocument();
  // The choice stays in this browser.
  expect(localStorage.getItem('shop')).toBe('shop-1');
});

test('each price says where it comes from, once for each food', async () => {
  renderApp('/basket');
  await choose();

  await userEvent.click(await screen.findByText('about €1.20'));

  expect(screen.getAllByText('about €1.20')).toHaveLength(1);
  expect(screen.getByText(/Wheat flour/)).toBeInTheDocument();
  expect(screen.getByRole('link', { name: 'shop.example' })).toHaveAttribute(
    'href',
    'https://www.shop.example/flour',
  );
  expect(screen.getByText(/Seen in another shop/)).toBeInTheDocument();
  expect(screen.getByText(/may have changed/)).toBeInTheDocument();
  expect(screen.getByText(/The amounts are hard to compare/)).toBeInTheDocument();
});

test('a person writes the price that they read', async () => {
  let sent: unknown;
  server.use(
    http.post('*/api/v1/me/shops/shop-1/prices', async ({ request }) => {
      sent = await request.json();
      return HttpResponse.json({ noted: ['eggs'], kept: [] });
    }),
  );
  renderApp('/basket');
  await choose();
  await userEvent.click(await screen.findByText('no price yet'));
  const form = within(screen.getByRole('group', { name: 'The price of eggs' }));

  await userEvent.type(form.getByLabelText('Price in EUR'), '3,49');
  await userEvent.clear(form.getByLabelText('For how much'));
  await userEvent.type(form.getByLabelText('For how much'), '12');
  await userEvent.click(form.getByRole('button', { name: 'Keep this price' }));

  await waitFor(() => {
    expect(sent).toEqual({
      prices: [{ food: 'eggs', price: '3.49', quantity: '12', unit: null, loose: false }],
    });
  });
});

test('a wrong price is forgotten', async () => {
  const forgotten = vi.fn();
  server.use(
    http.delete('*/api/v1/me/shops/shop-1/prices/price-1', () => {
      forgotten();
      return new HttpResponse(null, { status: 204 });
    }),
  );
  renderApp('/basket');
  await choose();
  await userEvent.click(await screen.findByText('about €1.20'));

  await userEvent.click(screen.getByRole('button', { name: 'Forget this price: flour' }));

  await waitFor(() => {
    expect(forgotten).toHaveBeenCalledOnce();
  });
});

test('an AI looks for the missing prices online, and the estimate follows', async () => {
  const search: PriceSearch = {
    ...{ id: 'search-1', shop_id: 'shop-1', status: 'queued', error: null },
    ...{ asked: ['eggs', 'flour'], found: [], not_found: [] },
  };
  let asked: unknown;
  let estimates = 0;
  server.use(
    http.post('*/api/v1/me/shops/shop-1/estimate', () => {
      estimates += 1;
      return HttpResponse.json(estimate);
    }),
    http.post('*/api/v1/assistant/price-searches', async ({ request }) => {
      asked = await request.json();
      return HttpResponse.json(search, { status: 202 });
    }),
    http.get('*/api/v1/assistant/price-searches/search-1', () =>
      HttpResponse.json({
        ...search,
        ...{ status: 'succeeded', found: ['eggs'], not_found: ['flour'] },
      }),
    ),
  );
  renderApp('/basket');
  const bill = await choose();
  const before = await within(bill).findByRole('button', { name: 'Find the prices online' });
  const first = estimates;

  await userEvent.click(before);

  expect(await within(bill).findByText(/Found: eggs\./)).toBeInTheDocument();
  expect(within(bill).getByText(/Nothing sure for: flour\./)).toBeInTheDocument();
  expect(asked).toMatchObject({ shop_id: 'shop-1', basket: { use_pantry: true } });
  await waitFor(() => {
    expect(estimates).toBeGreaterThan(first);
  });
});

test('a first shop is added, in the currency of its country', async () => {
  shops = [];
  let sent: unknown;
  server.use(
    http.get('*/api/v1/countries', () =>
      HttpResponse.json({
        items: [{ code: 'CH', name: 'Switzerland', continent: 'Europe', recipe_count: 0 }],
      }),
    ),
    http.post('*/api/v1/me/shops', async ({ request }) => {
      sent = await request.json();
      shops = [market];
      return HttpResponse.json(market, { status: 201 });
    }),
  );
  renderApp('/basket');

  await userEvent.type(await screen.findByLabelText('Name of the shop'), 'Corner Market');
  await userEvent.selectOptions(screen.getByLabelText('Country'), 'CH');
  expect(screen.getByLabelText('Currency')).toHaveValue('CHF');
  await userEvent.click(screen.getByRole('button', { name: 'Add this shop' }));

  // It is chosen at once.
  expect(await screen.findByText('About €1.20')).toBeInTheDocument();
  expect(sent).toEqual({ name: 'Corner Market', place: '', country: 'CH', currency: 'CHF' });
});

test('the printed list takes the shop along', async () => {
  let shop: string | null = null;
  URL.createObjectURL = vi.fn(() => 'blob:list');
  vi.spyOn(HTMLAnchorElement.prototype, 'click').mockImplementation(() => undefined);
  server.use(
    http.post('*/api/v1/basket/pdf', ({ request }) => {
      shop = new URL(request.url).searchParams.get('shop');
      return new HttpResponse('%PDF', { headers: { 'content-type': 'application/pdf' } });
    }),
  );
  renderApp('/basket');
  await choose();

  await userEvent.click(screen.getByRole('button', { name: 'Download the list as a PDF' }));

  await screen.findByText(/Your list is ready/);
  expect(shop).toBe('shop-1');
});

test('a shop that was taken out elsewhere is no longer chosen', async () => {
  localStorage.setItem('shop', 'another');
  renderApp('/basket');

  expect(await screen.findByLabelText('Where you shop')).toHaveValue('');
  expect(screen.queryByText(/About/)).not.toBeInTheDocument();
});

test('a visitor is told what an account adds', async () => {
  server.use(
    http.get('*/api/v1/auth/session', () => HttpResponse.json({ user: null, csrf_token: null })),
  );
  renderApp('/basket');

  expect(await screen.findByRole('link', { name: /Sign in to choose your shop/ })).toBeVisible();
});
