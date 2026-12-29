import { screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { expect, test } from 'vitest';

import type { DuelView } from '@/lib/api';
import { tagineSummary } from '@/test/recipes';
import { renderApp } from '@/test/render';
import { ada, server, signedInAs } from '@/test/server';

const harira = { ...tagineSummary, slug: 'harira', title: 'Harira' };
const duel: DuelView = {
  id: '0198c0de-0000-7000-8000-000000000001',
  left: { recipe: tagineSummary, cooked: true, votes: null },
  right: { recipe: harira, cooked: false, votes: null },
  closes_on: '2027-03-01',
  closed: false,
  voters: 1,
  my_vote: null,
  can_vote: false,
  can_withdraw: false,
};

const show = (...duels: DuelView[]) => {
  signedInAs(ada);
  server.use(http.get('*/api/v1/duels', () => HttpResponse.json({ items: duels })));
};

test('the score stays hidden until both dishes are cooked and the person votes', async () => {
  show(duel);
  renderApp('/duels');

  const ring = await screen.findByRole('article', { name: 'Chicken tagine or Harira' });
  expect(within(ring).getByText(/Cook both to vote/)).toBeInTheDocument();
  expect(within(ring).queryByRole('button', { name: /better/ })).not.toBeInTheDocument();
  expect(within(ring).queryByText(/^Votes/)).not.toBeInTheDocument();
});

test('a vote shows the score', async () => {
  let current: DuelView = { ...duel, right: { ...duel.right, cooked: true }, can_vote: true };
  signedInAs(ada);
  server.use(
    http.get('*/api/v1/duels', () => HttpResponse.json({ items: [current] })),
    http.post('*/api/v1/duels/:id/vote', async ({ request }) => {
      expect(await request.json()).toEqual({ slug: 'harira' });
      current = {
        ...current,
        left: { ...current.left, votes: 1 },
        right: { ...current.right, votes: 1 },
        voters: 2,
        my_vote: 'harira',
      };
      return HttpResponse.json(current);
    }),
  );
  renderApp('/duels');

  await userEvent.click(await screen.findByRole('button', { name: 'Harira is better' }));

  expect(await screen.findAllByText('Votes: 1')).toHaveLength(2);
  expect(screen.getByRole('button', { name: 'Harira is better' })).toHaveAttribute(
    'aria-pressed',
    'true',
  );
});

test('the end names the winner', async () => {
  show({
    ...duel,
    closed: true,
    voters: 3,
    left: { ...duel.left, votes: 2 },
    right: { ...duel.right, votes: 1 },
  });
  renderApp('/duels');

  expect(await screen.findByText(/Chicken tagine wins/)).toBeInTheDocument();
});
