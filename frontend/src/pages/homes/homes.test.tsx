import { screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { expect, test } from 'vitest';

import type { HomeView, Vote } from '@/lib/api';
import { tagineSummary } from '@/test/recipes';
import { renderApp } from '@/test/render';
import { ada, refusal, server, signedInAs } from '@/test/server';

const mate = { handle: 'bob', display_name: 'Bob', you: false, joined_at: '2026-12-29T10:00:00Z' };
const me = { handle: 'ada', display_name: 'Ada', you: true, joined_at: '2026-12-28T10:00:00Z' };
const lilas: HomeView = { name: 'Rue des Lilas', members: [me, mate], link_until: null };

const live = (home: HomeView | null) => {
  signedInAs(ada);
  server.use(http.get('*/api/v1/me/home', () => HttpResponse.json({ home })));
};

const dish = (slug: string, title: string) => ({
  recipe: { ...tagineSummary, slug, title },
  votes: null,
  left_out: [] as string[],
});
const vote: Vote = {
  id: 'v1',
  day: '2027-01-05',
  started_by: 'Bob',
  yours: false,
  closes_at: '2027-01-05T17:00:00Z',
  open: true,
  dishes: [dish('harira', 'Harira'), { ...dish('dal', 'Dal'), left_out: ['peanuts'] }],
  voted: 1,
  members: 2,
  mine: null,
  winner: null,
};

test('says who sees what before a home starts', async () => {
  live(null);
  const asked: unknown[] = [];
  server.use(
    http.post('*/api/v1/me/home', async ({ request }) => {
      asked.push(await request.json());
      live(lilas);
      return HttpResponse.json({ home: lilas }, { status: 201 });
    }),
  );
  renderApp('/our-home');

  const shared = await screen.findByRole('region', { name: 'Everyone at home sees and changes' });
  expect(within(shared).getAllByRole('listitem')).toHaveLength(3);
  const own = screen.getByRole('region', { name: 'Yours alone, always' });
  expect(within(own).getByText(/allergies/)).toBeInTheDocument();

  await userEvent.type(screen.getByLabelText('Name on the door'), 'Rue des Lilas');
  await userEvent.click(screen.getByRole('button', { name: 'Start our home' }));

  expect(await screen.findByRole('heading', { name: 'Rue des Lilas' })).toBeInTheDocument();
  expect(asked).toEqual([{ name: 'Rue des Lilas' }]);
});

test('an invitation is one link', async () => {
  live(lilas);
  server.use(
    http.post('*/api/v1/me/home/link', () =>
      HttpResponse.json({ secret: 's3cret', until: '2027-01-05T10:00:00Z' }),
    ),
  );
  renderApp('/our-home');

  await userEvent.click(await screen.findByRole('button', { name: 'Invite someone' }));

  expect(await screen.findByText(/\/join#token=s3cret$/)).toBeInTheDocument();
});

test('the first of the home takes someone out, after a question', async () => {
  live(lilas);
  const taken: string[] = [];
  server.use(
    http.delete('*/api/v1/me/home/members/:handle', ({ params }) => {
      taken.push(String(params.handle));
      return new HttpResponse(null, { status: 204 });
    }),
  );
  renderApp('/our-home');

  await userEvent.click(await screen.findByRole('button', { name: 'Take Bob out' }));
  expect(taken).toEqual([]);
  await userEvent.click(screen.getByRole('button', { name: 'Yes, take out' }));

  expect(taken).toEqual(['bob']);
});

test('the others cannot take anyone out', async () => {
  live({ ...lilas, members: [mate, me] });
  renderApp('/our-home');

  await screen.findByRole('heading', { name: 'Rue des Lilas' });
  expect(screen.queryByRole('button', { name: /Take .* out/ })).not.toBeInTheDocument();
  expect(screen.getByRole('button', { name: 'Leave this home' })).toBeInTheDocument();
});

test('a link shows the home and what will be shared, and waits for a yes', async () => {
  live(null);
  const secrets: (string | null)[] = [];
  server.use(
    http.get('*/api/v1/homes/held', () =>
      HttpResponse.json({ name: 'Rue des Lilas', members: ['Bob', 'Eve'] }),
    ),
    http.post('*/api/v1/homes/held/join', ({ request }) => {
      secrets.push(request.headers.get('X-Link-Secret'));
      live(lilas);
      return HttpResponse.json({ home: lilas });
    }),
  );
  renderApp('/join#token=0123456789abcdefghijk');

  expect(await screen.findByText('Bob and Eve live here.')).toBeInTheDocument();
  expect(
    screen.getByRole('region', { name: 'Everyone at home sees and changes' }),
  ).toBeInTheDocument();
  expect(secrets).toEqual([]);
  await userEvent.click(screen.getByRole('button', { name: 'Come in' }));

  expect(await screen.findByRole('heading', { name: 'Who lives here' })).toBeInTheDocument();
  expect(secrets).toEqual(['0123456789abcdefghijk']);
});

test('a link is not lost at the door of the sign-in', async () => {
  server.use(
    http.post('*/api/v1/auth/login', () => HttpResponse.json({ user: ada, csrf_token: 'c' })),
    http.get('*/api/v1/homes/held', () => refusal(404, 'not_found')),
  );
  renderApp('/join#token=0123456789abcdefghijk');

  await userEvent.type(await screen.findByLabelText(/Email/), 'ada@example.com');
  await userEvent.type(screen.getByLabelText(/^Password/), 'correct horse battery');
  await userEvent.click(screen.getByRole('button', { name: 'Sign in' }));

  expect(
    await screen.findByRole('heading', { name: 'This link opens no home' }),
  ).toBeInTheDocument();
});

test('a vote without a home points to the home', async () => {
  signedInAs(ada);
  server.use(http.get('*/api/v1/me/home/votes', () => refusal(409, 'no_home')));
  renderApp('/vote');

  expect(await screen.findByRole('link', { name: 'Start or join a home' })).toHaveAttribute(
    'href',
    '/our-home',
  );
});

test('a person votes and does not see the count yet', async () => {
  signedInAs(ada);
  let current = vote;
  server.use(
    http.get('*/api/v1/me/home/votes', () => HttpResponse.json({ items: [current] })),
    http.post('*/api/v1/me/home/votes/v1/ballot', async ({ request }) => {
      expect(await request.json()).toEqual({ slug: 'harira' });
      current = { ...vote, mine: 'harira' };
      return HttpResponse.json(current);
    }),
  );
  renderApp('/vote');

  expect(await screen.findByText('You leave out: peanuts.')).toBeInTheDocument();
  await userEvent.click(screen.getByRole('button', { name: 'I want Harira' }));

  expect(await screen.findByRole('button', { name: 'I want Harira' })).toHaveAttribute(
    'aria-pressed',
    'true',
  );
  expect(screen.getByText(/1 of 2 have voted/)).toBeInTheDocument();
  expect(screen.queryByText(/Votes:/)).not.toBeInTheDocument();
});

test('the winner can go on the plan', async () => {
  signedInAs(ada);
  const planned: unknown[] = [];
  const over: Vote = {
    ...vote,
    open: false,
    voted: 2,
    winner: 'dal',
    dishes: vote.dishes.map((one, index) => ({ ...one, votes: index * 2 })),
  };
  server.use(
    http.get('*/api/v1/me/home/votes', () => HttpResponse.json({ items: [over] })),
    http.post('*/api/v1/me/meal-plan/entries', async ({ request }) => {
      planned.push(await request.json());
      return HttpResponse.json({}, { status: 201 });
    }),
  );
  renderApp('/vote');

  expect(await screen.findByText('We eat: Dal')).toBeInTheDocument();
  await userEvent.click(screen.getByRole('button', { name: 'Put it on the plan' }));

  expect(await screen.findByRole('link', { name: 'See the week' })).toBeInTheDocument();
  expect(planned).toEqual([{ slug: 'dal', day: '2027-01-05', slot: 'dinner' }]);
});

test('the site can choose the three dishes', async () => {
  signedInAs(ada);
  const asked: { slugs?: string[] }[] = [];
  server.use(
    http.get('*/api/v1/me/home/votes', () => HttpResponse.json({ items: [] })),
    http.post('*/api/v1/me/home/votes', async ({ request }) => {
      asked.push((await request.json()) as { slugs?: string[] });
      return HttpResponse.json(vote, { status: 201 });
    }),
  );
  renderApp('/vote');

  await userEvent.click(await screen.findByRole('button', { name: 'Ask everyone' }));

  expect(
    await screen.findByText('The question is asked. Everyone has a line in the news.'),
  ).toBeInTheDocument();
  expect(asked[0]?.slugs).toEqual([]);
});
