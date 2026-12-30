import { screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { delay, http, HttpResponse } from 'msw';
import { afterEach, expect, test, vi } from 'vitest';

import { addTick, dropTicks, readTicks, withTicks } from '@/lib/ticks';
import type { Shopping } from '@/lib/api';
import { renderApp } from '@/test/render';
import { ada, server, signedInAs } from '@/test/server';

const nothing = { quantity: null, unit: null, sources: [], at_home: null, bought: false };
const list: Shopping = {
  id: 'l1',
  name: 'Market',
  created_at: '2027-01-04',
  items: [
    { id: 'i1', name: 'flour', ...nothing },
    { id: 'i2', name: 'eggs', ...nothing },
  ],
};
const LINE = '*/api/v1/me/shopping-lists/l1/items/:id';

afterEach(() => {
  dropTicks();
});

function network(online: boolean) {
  vi.spyOn(navigator, 'onLine', 'get').mockReturnValue(online);
  window.dispatchEvent(new Event(online ? 'online' : 'offline'));
}

test('a tick without network stays, waits, and is told when the network is back', async () => {
  signedInAs(ada);
  const told: unknown[] = [];
  let reachable = false;
  let bought = false;
  server.use(
    http.get('*/api/v1/me/shopping-lists/l1', async () => {
      // The new list comes a moment after the tick was told: the box must not blink meanwhile.
      if (bought) await delay(300);
      return HttpResponse.json({
        ...list,
        items: list.items.map((item) => (item.id === 'i1' ? { ...item, bought } : item)),
      });
    }),
    http.patch(LINE, async ({ request, params }) => {
      if (!reachable) return HttpResponse.error();
      told.push([params.id, await request.json()]);
      bought = true;
      return HttpResponse.json({ ...list.items[0], bought });
    }),
  );
  renderApp('/shopping/l1');
  const flour = await screen.findByRole('checkbox', { name: 'flour' });
  network(false);

  await userEvent.click(flour);

  expect(await screen.findByText('Ticks that wait for the network: 1')).toBeInTheDocument();
  expect(screen.getByRole('link', { name: /No network/ })).toHaveAttribute('href', '/pocket');
  expect(screen.getByRole('checkbox', { name: 'flour' })).toBeChecked();
  expect(screen.queryByRole('alert')).not.toBeInTheDocument();

  // The network says that it is back a moment before the site answers.
  network(true);
  await waitFor(() => {
    expect(screen.queryByRole('link', { name: /No network/ })).not.toBeInTheDocument();
  });
  expect(told).toEqual([]);
  reachable = true;

  await waitFor(
    () => {
      expect(told).toEqual([['i1', { bought: true }]]);
    },
    { timeout: 4000 },
  );
  await waitFor(() => {
    expect(screen.queryByText(/Ticks that wait/)).not.toBeInTheDocument();
  });
  expect(screen.getByRole('checkbox', { name: 'flour' })).toBeChecked();
});

test('only the last word on a line waits', () => {
  const tick = { person: 'ada', list: 'l1', item: 'i1', bought: true };
  addTick(tick);
  addTick({ ...tick, bought: false });

  expect(readTicks()).toEqual([{ ...tick, bought: false }]);
  expect(withTicks(list, readTicks()).items[0]?.bought).toBe(false);
});

test('signing out leaves no tick behind', async () => {
  signedInAs(ada);
  server.use(http.post('*/api/v1/auth/logout', () => new HttpResponse(null, { status: 204 })));
  addTick({ person: 'ada', list: 'l1', item: 'i1', bought: true });
  network(false);
  renderApp('/account');

  await userEvent.click(await screen.findByRole('button', { name: 'Sign out' }));

  await waitFor(() => {
    expect(readTicks()).toEqual([]);
  });
});

test('the page says how to install the site, and what this browser cannot do', async () => {
  signedInAs(ada);
  renderApp('/pocket');

  const install = await screen.findByRole('region', { name: 'Put it on your screen' });
  expect(within(install).getByText(/iPhone/)).toBeInTheDocument();
  expect(screen.getByText(/This browser keeps nothing/)).toBeInTheDocument();
});
