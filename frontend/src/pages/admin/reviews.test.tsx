import { screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { expect, test } from 'vitest';

import type { ReviewPage } from '@/lib/api';
import { tagine, tagineSummary } from '@/test/recipes';
import { renderApp } from '@/test/render';
import { ada, refusal, server, signedInAs } from '@/test/server';

const waiting: ReviewPage = {
  id: 'r1',
  version_id: 'v1',
  title: tagine.title,
  origin: 'user',
  author: { handle: 'bob', display_name: 'Bob' },
  first_time: true,
  submitted_at: '2026-01-02T10:00:00Z',
  recipe: tagine,
  card: tagineSummary,
};

function openReviews() {
  signedInAs({ ...ada, role: 'administrator' });
  const decisions: unknown[] = [];
  let items = [waiting];
  server.use(
    http.get('*/api/v1/admin/reviews', () =>
      HttpResponse.json({
        items,
        total: items.length,
        countries: [{ code: 'MA', name: 'Morocco', count: 1 }],
      }),
    ),
    http.post('*/api/v1/admin/reviews/approve', async ({ request }) => {
      decisions.push(['all', await request.json()]);
      items = [];
      return HttpResponse.json({ approved: 1, left: [] });
    }),
    http.get('*/api/v1/admin/recipes/hidden', () => HttpResponse.json({ items: [] })),
    http.get('*/api/v1/admin/reviews/r1', () => HttpResponse.json(waiting)),
    http.post('*/api/v1/admin/reviews/r1/:decision', async ({ request, params }) => {
      decisions.push([params.decision, await request.json()]);
      items = [];
      return new HttpResponse(null, { status: 204 });
    }),
  );
  return decisions;
}

test('an administrator reads a recipe, then publishes what was read', async () => {
  const decisions = openReviews();
  renderApp('/admin/reviews');

  await userEvent.click(await screen.findByRole('link', { name: 'Chicken tagine' }));
  expect(await screen.findByText('Brown the chicken.')).toBeInTheDocument();
  await userEvent.click(screen.getByRole('button', { name: 'Approve and publish' }));

  expect(await screen.findByText('Nothing is waiting.')).toBeInTheDocument();
  expect(decisions).toEqual([['approve', { version_id: 'v1' }]]);
});

test('all that is shown can be published, after one question', async () => {
  const decisions = openReviews();
  renderApp('/admin/reviews');

  await userEvent.selectOptions(await screen.findByLabelText('Country'), 'Morocco (1)');
  await userEvent.click(await screen.findByRole('button', { name: 'Approve the 1 shown' }));
  expect(decisions).toEqual([]);
  await userEvent.click(screen.getByRole('button', { name: 'Publish them' }));

  expect(await screen.findByText('Nothing is waiting.')).toBeInTheDocument();
  expect(decisions).toEqual([['all', { recipes: [{ id: 'r1', version_id: 'v1' }] }]]);
});

test('a recipe goes back with its reason', async () => {
  const decisions = openReviews();
  renderApp('/admin/reviews/r1');

  await userEvent.type(await screen.findByLabelText('What should change?'), 'How hot?');
  await userEvent.click(screen.getByRole('button', { name: 'Send back' }));

  expect(await screen.findByText('Nothing is waiting.')).toBeInTheDocument();
  expect(decisions).toEqual([['return', { version_id: 'v1', note: 'How hot?' }]]);
});

test('a version sent meanwhile is not approved', async () => {
  openReviews();
  server.use(http.post('*/api/v1/admin/reviews/r1/approve', () => refusal(409, 'review_changed')));
  renderApp('/admin/reviews/r1');

  await userEvent.click(await screen.findByRole('button', { name: 'Approve and publish' }));

  expect(await screen.findByRole('alert')).toHaveTextContent('has sent another version');
});

test('members are kept out', async () => {
  signedInAs(ada);
  renderApp('/admin/reviews');

  expect(
    await screen.findByRole('heading', { name: 'Reserved for administrators' }),
  ).toBeInTheDocument();
});

test.each([
  ['bob', 'member', ['Edit this recipe'], ['Hide this recipe from readers']],
  ['ada', 'administrator', ['Hide this recipe from readers'], ['Edit this recipe']],
  ['ada', 'member', [], ['Edit this recipe', 'Hide this recipe from readers']],
] as const)('%s as %s has the right tools under a recipe', async (handle, role, seen, hidden) => {
  signedInAs({ ...ada, handle, role });
  const author = { handle: 'bob', display_name: 'Bob' };
  server.use(http.get('*/api/v1/recipes/:slug', () => HttpResponse.json({ ...tagine, author })));
  renderApp('/recipes/chicken-tagine');

  expect(await screen.findByRole('link', { name: 'Bob' })).toHaveAttribute('href', '/cooks/bob');
  await screen.findByRole('link', { name: 'My kitchen' });
  for (const name of seen) expect(screen.getByText(name)).toBeInTheDocument();
  for (const name of hidden) expect(screen.queryByText(name)).not.toBeInTheDocument();
});
