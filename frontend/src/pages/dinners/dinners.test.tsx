import { screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { expect, test } from 'vitest';

import type { Room, Seat } from '@/lib/api';
import { tagine, tagineSummary } from '@/test/recipes';
import { renderApp } from '@/test/render';
import { ada, server, signedInAs } from '@/test/server';

const seat: Seat = { name: 'Ada', joined: true, steps_done: 0, seated: false };

function room(changes: Partial<Room> = {}): Room {
  const now = Date.now();
  return {
    id: 'd1',
    recipe: tagineSummary,
    now: new Date(now).toISOString(),
    serve_at: new Date(now + 3600_000).toISOString(),
    seconds: 3900,
    steps: [3900, 3600].map((starts_before, index) => ({
      dish: 0,
      step: index + 1,
      instruction: index === 0 ? 'Brown the chicken.' : 'Cover and simmer.',
      starts_before,
      seconds: 300,
      hands: index === 0,
      estimated: false,
    })),
    host: seat,
    guest: { ...seat, name: null, joined: false },
    mine: 'host',
    ...changes,
  };
}

test('a dinner is planned from a recipe, and gives a link to send', async () => {
  signedInAs(ada);
  const asked: unknown[] = [];
  server.use(
    http.get('*/api/v1/recipes/chicken-tagine', () => HttpResponse.json(tagine)),
    http.post('*/api/v1/me/dinners', async ({ request }) => {
      asked.push(await request.json());
      return HttpResponse.json({ dinner: room(), secret: 's3cret' }, { status: 201 });
    }),
  );
  renderApp('/dinners?recipe=chicken-tagine');

  await userEvent.click(await screen.findByRole('button', { name: 'Set the two tables' }));

  expect(await screen.findByText(/\/together#token=s3cret$/)).toBeInTheDocument();
  expect(asked).toEqual([
    { slug: 'chicken-tagine', serve_at: expect.stringMatching(/Z$/) as string },
  ]);
  expect(screen.getByRole('link', { name: 'Go to our table' })).toHaveAttribute(
    'href',
    '/dinners/d1',
  );
});

test('the guest comes without an account, and says how far they are', async () => {
  const sent: unknown[] = [];
  let guest: Seat = { name: null, joined: false, steps_done: 0, seated: false };
  const answer = () => HttpResponse.json(room({ mine: 'guest', guest }));
  server.use(
    http.get('*/api/v1/dinners/guest', ({ request }) => {
      expect(request.headers.get('X-Link-Secret')).toBe('s3cret');
      return answer();
    }),
    http.post('*/api/v1/dinners/guest/progress', async ({ request }) => {
      const change = (await request.json()) as Partial<Seat>;
      sent.push(change);
      guest = { ...guest, joined: true, ...change };
      return answer();
    }),
  );
  renderApp('/together#token=s3cret');

  await userEvent.type(await screen.findByLabelText('Your first name'), 'Rose');
  await userEvent.click(screen.getByRole('button', { name: 'Come to the table' }));
  expect(await screen.findByText('It is time for step 1.')).toBeInTheDocument();
  await userEvent.click(screen.getByRole('button', { name: 'Step 1: done' }));

  expect(await screen.findByText('1 of 2 steps done')).toBeInTheDocument();
  expect(sent).toEqual([{ name: 'Rose' }, { steps_done: 1 }]);
});

test('both kitchens at the table: dinner begins', async () => {
  signedInAs(ada);
  const seated = { ...seat, steps_done: 2, seated: true };
  server.use(
    http.get('*/api/v1/me/dinners/d1', () =>
      HttpResponse.json(room({ host: seated, guest: { ...seated, name: 'Rose' } })),
    ),
  );
  renderApp('/dinners/d1');

  expect(await screen.findByText(/You are both at the table/)).toBeInTheDocument();
  const table = screen.getByRole('region', { name: 'The table' });
  expect(within(table).getByText('Rose')).toBeInTheDocument();
});

test('a link that opens nothing says so', async () => {
  renderApp('/together');

  expect(
    await screen.findByRole('heading', { level: 1, name: 'This table is not set' }),
  ).toBeInTheDocument();
});
