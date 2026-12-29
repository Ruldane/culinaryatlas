import { screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { expect, test } from 'vitest';

import type { Menu, SupperItem } from '@/lib/api';
import { tagineSummary } from '@/test/recipes';
import { renderApp } from '@/test/render';
import { ada, refusal, server, signedInAs } from '@/test/server';

const menu: Menu = {
  name: 'Chez Ada',
  host: 'Ada',
  opens_at: '2027-01-09T18:30:00Z',
  coin: 'songs',
  dishes: [{ recipe: tagineSummary, price: 1 }],
  seats_left: 4,
  can_book: true,
};
const supper: SupperItem = {
  ...menu,
  id: 's1',
  seats: 6,
  bookings: [{ id: 'b1', name: 'Rose', guests: 2, avoids: 'Peanuts' }],
};

test('a person writes a menu, and the sign follows', async () => {
  signedInAs(ada);
  const asked: unknown[] = [];
  server.use(
    http.get('*/api/v1/me/restaurants', () => HttpResponse.json({ items: [] })),
    http.get('*/api/v1/recipes', () =>
      HttpResponse.json({ items: [tagineSummary], next_cursor: null }),
    ),
    http.post('*/api/v1/me/restaurants', async ({ request }) => {
      asked.push(await request.json());
      return HttpResponse.json({ supper, secret: 's3cret' }, { status: 201 });
    }),
  );
  renderApp('/restaurant');

  await userEvent.type(await screen.findByLabelText('Name of the restaurant'), 'Chez Ada');
  await userEvent.type(screen.getByLabelText('Add a dish to the menu'), 'tagine');
  await userEvent.click(await screen.findByRole('button', { name: /Chicken tagine/ }));
  const front = screen.getByRole('region', { name: 'Your restaurant from the street' });
  expect(within(front).getByText('Chez Ada')).toBeInTheDocument();
  expect(within(front).getByText('3 smiles')).toBeInTheDocument();
  await userEvent.click(screen.getByRole('radio', { name: 'Songs' }));
  expect(within(front).getByText('3 songs')).toBeInTheDocument();
  await userEvent.click(screen.getByRole('button', { name: 'Open the restaurant' }));

  expect(await screen.findByText(/\/table-for-you#token=s3cret$/)).toBeInTheDocument();
  expect(asked).toEqual([
    expect.objectContaining({
      name: 'Chez Ada',
      seats: 6,
      coin: 'songs',
      dishes: [{ slug: 'chicken-tagine', price: 3 }],
    }),
  ]);
});

test('the host sees who comes and what they avoid', async () => {
  signedInAs(ada);
  server.use(http.get('*/api/v1/me/restaurants', () => HttpResponse.json({ items: [supper] })));
  renderApp('/restaurant');

  const mine = await screen.findByRole('article', { name: 'Chez Ada' });
  expect(within(mine).getByText('Rose')).toBeInTheDocument();
  expect(within(mine).getByText('Avoids: Peanuts')).toBeInTheDocument();
  expect(within(mine).getByText('1 song')).toBeInTheDocument();
  expect(within(mine).getByRole('button', { name: 'Print the bills' })).toBeInTheDocument();
});

test('a guest books without an account', async () => {
  const asked: unknown[] = [];
  server.use(
    http.get('*/api/v1/restaurants/held', ({ request }) => {
      expect(request.headers.get('X-Link-Secret')).toBe('s3cret');
      return HttpResponse.json(menu);
    }),
    http.post('*/api/v1/restaurants/held/bookings', async ({ request }) => {
      asked.push(await request.json());
      return HttpResponse.json({ ...menu, seats_left: 1 }, { status: 201 });
    }),
  );
  renderApp('/table-for-you#token=s3cret');

  await userEvent.type(await screen.findByLabelText('Your first name'), 'Rose');
  await userEvent.clear(screen.getByLabelText('How many are you?'));
  await userEvent.type(screen.getByLabelText('How many are you?'), '3');
  await userEvent.type(screen.getByLabelText('What must not be on the plate?'), 'Peanuts');
  await userEvent.click(screen.getByRole('button', { name: 'Book the table' }));

  expect(await screen.findByText(/Your table is booked/)).toBeInTheDocument();
  expect(asked).toEqual([{ name: 'Rose', guests: 3, avoids: 'Peanuts' }]);
});

test('an old link opens nothing', async () => {
  server.use(http.get('*/api/v1/restaurants/held', () => refusal(404, 'not_found')));
  renderApp('/table-for-you#token=old');

  expect(await screen.findByText('No restaurant behind this link')).toBeInTheDocument();
});
