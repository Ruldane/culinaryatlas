import { screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { afterEach, expect, test } from 'vitest';

import type { PlateCost, SeenLine, ShopItem } from '@/lib/api';
import { today } from '@/i18n/days';
import { tagine } from '@/test/recipes';
import { renderApp } from '@/test/render';
import { ada, server, signedInAs } from '@/test/server';

const shop: ShopItem = {
  id: 's1',
  name: 'Corner Market',
  place: 'Lyon',
  country: 'FR',
  currency: 'EUR',
};
const milk: SeenLine = {
  name: 'milk',
  product: 'LAIT 1L',
  packs: 2,
  quantity: '1',
  unit: 'l',
  price: '2.30',
  loose: false,
  sure: true,
};

afterEach(() => {
  localStorage.clear();
});

function live(reads_photos: boolean, lines: SeenLine[] = []) {
  signedInAs(ada);
  const sent: unknown[] = [];
  const photo = { id: 'p1', status: 'queued', lines: [], shop: '', day: null, currency: null };
  server.use(
    http.get('*/api/v1/me/pantry/items', () => HttpResponse.json({ items: [], reads_photos })),
    http.get('*/api/v1/me/shops', () => HttpResponse.json({ items: [shop], can_search: false })),
    http.post('*/api/v1/assistant/receipt-images', () =>
      HttpResponse.json({ ...photo, error: null }, { status: 202 }),
    ),
    http.get('*/api/v1/assistant/receipt-images/p1', () =>
      HttpResponse.json({
        ...photo,
        status: 'succeeded',
        lines,
        shop: 'CORNER MARKET SAS',
        day: today(),
        error: null,
      }),
    ),
    http.post('*/api/v1/me/receipts', async ({ request }) => {
      sent.push(await request.json());
      return HttpResponse.json({ added: ['whole milk'], priced: ['whole milk'] }, { status: 201 });
    }),
  );
  return sent;
}

test('a photo becomes lines to check, then the pantry and the prices', async () => {
  const sent = live(true, [milk, { ...milk, name: 'bag', product: 'SAC', sure: false }]);
  renderApp('/receipt');
  const file = new File(['pixels'], 'receipt.jpg', { type: 'image/jpeg' });

  await userEvent.upload(await screen.findByLabelText(/photo of the receipt/), file);

  // The name on the paper finds the shop of the person.
  expect(await screen.findByLabelText('Which shop is it?')).toHaveValue('s1');
  expect(screen.getByRole('checkbox', { name: 'Add milk' })).toBeChecked();
  expect(screen.getByRole('checkbox', { name: 'Add bag' })).not.toBeChecked();
  const line = within(screen.getByRole('group', { name: 'Add milk' }));
  expect(line.getByLabelText('Paid for the line, in EUR')).toHaveValue('2.30');
  await userEvent.clear(line.getByLabelText('Name'));
  await userEvent.type(line.getByLabelText('Name'), 'whole milk');
  await userEvent.click(screen.getByRole('button', { name: 'Put it all away' }));

  expect(await screen.findByText('Prices kept: whole milk.')).toBeInTheDocument();
  expect(sent).toEqual([
    {
      shop_id: 's1',
      day: today(),
      lines: [
        {
          name: 'whole milk',
          product: 'LAIT 1L',
          packs: 2,
          quantity: '1',
          unit: 'l',
          price: '2.30',
          loose: false,
          frozen: false,
        },
      ],
    },
  ]);
});

test('without the AI, the lines are written by hand', async () => {
  const sent = live(false);
  renderApp('/receipt');

  expect(await screen.findByText(/Photos are not open to you yet/)).toBeInTheDocument();
  const line = within(await screen.findByRole('group', { name: 'Add line 1' }));
  await userEvent.type(line.getByLabelText('Name'), 'peas');
  await userEvent.selectOptions(line.getByLabelText('Where?'), 'Freezer');
  await userEvent.click(screen.getByRole('button', { name: 'Put it all away' }));

  expect(await screen.findByText(/In your pantry/)).toBeInTheDocument();
  expect(sent).toEqual([
    expect.objectContaining({
      shop_id: null,
      lines: [expect.objectContaining({ name: 'peas', packs: 1, price: null, frozen: true })],
    }),
  ]);
});

test('a recipe says what a plate costs in the chosen shop', async () => {
  signedInAs(ada);
  localStorage.setItem('shop', 's1');
  const cost: PlateCost = {
    shop,
    servings: 4,
    dish: '8.40',
    plate: '2.10',
    foods: [{ name: 'chicken', cost: '8.40', rough: true, old: false }],
    missing: [{ name: 'saffron', needed: '1 g' }],
    staples: ['salt'],
  };
  server.use(
    http.get('*/api/v1/recipes/chicken-tagine', () => HttpResponse.json(tagine)),
    http.get('*/api/v1/me/kept/:slug', () =>
      HttpResponse.json({ favorite: false, collections: [] }),
    ),
    http.get('*/api/v1/me/shops', () => HttpResponse.json({ items: [shop], can_search: false })),
    http.get('*/api/v1/me/shops/s1/plates/chicken-tagine', () => HttpResponse.json(cost)),
  );
  renderApp('/recipes/chicken-tagine');

  // One price is missing, so it is a floor.
  await userEvent.click(await screen.findByText('A plate: €2.10 or more'));
  expect(screen.getByText(/The dish costs about €8.40, for 4/)).toBeInTheDocument();
  expect(screen.getByText(/saffron/)).toBeInTheDocument();
  expect(screen.getByText(/most kitchens have it: salt/)).toBeInTheDocument();
});
