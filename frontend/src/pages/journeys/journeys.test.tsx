import { screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { expect, test } from 'vitest';

import type { JourneyState } from '@/lib/api';
import { tagineSummary } from '@/test/recipes';
import { renderApp } from '@/test/render';
import { ada, server, signedInAs } from '@/test/server';

const france = { code: 'FR', name: 'France', place: 1, dinner: null };
const morocco = { code: 'MA', name: 'Morocco', place: 2, dinner: null };

const journey: JourneyState = {
  started_on: '2027-01-02',
  cooked: 1,
  finished_on: null,
  stops: [{ ...france, dinner: { title: 'Pot-au-feu', cooked_on: '2027-01-03' } }, morocco],
  next: morocco,
  recipes: [tagineSummary],
};

test('a person leaves, and sees the next dinner', async () => {
  let started = false;
  signedInAs(ada);
  server.use(
    http.get('*/api/v1/me/journey', () =>
      HttpResponse.json({ journey: started ? journey : null, ready: 2 }),
    ),
    http.post('*/api/v1/me/journey', () => {
      started = true;
      return HttpResponse.json({ journey, ready: 2 }, { status: 201 });
    }),
  );
  renderApp('/journey');

  await userEvent.click(await screen.findByRole('button', { name: 'Leave today' }));

  const next = await screen.findByRole('region', { name: 'Dinner 2: Morocco' });
  expect(within(next).getByRole('link', { name: 'Chicken tagine' })).toBeInTheDocument();
  const stops = screen.getByRole('region', { name: 'The road' });
  expect(within(stops).getAllByRole('listitem')).toHaveLength(2);
  expect(within(stops).getByText(/Pot-au-feu/)).toBeInTheDocument();
});

test('the last dinner brings home, and the journey can end', async () => {
  let ended = false;
  const home = { ...journey, cooked: 2, next: null, recipes: [], finished_on: '2027-02-01' };
  signedInAs(ada);
  server.use(
    http.get('*/api/v1/me/journey', () =>
      HttpResponse.json({ journey: ended ? null : home, ready: 2 }),
    ),
    http.delete('*/api/v1/me/journey', () => {
      ended = true;
      return new HttpResponse(null, { status: 204 });
    }),
  );
  renderApp('/journey');

  expect(await screen.findByText(/Home again/)).toBeInTheDocument();
  await userEvent.click(screen.getByRole('button', { name: 'End this journey' }));
  await userEvent.click(screen.getByRole('button', { name: 'End this journey' }));

  expect(await screen.findByRole('button', { name: 'Leave today' })).toBeInTheDocument();
});
