import { screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { afterEach, beforeEach, expect, test } from 'vitest';

import type { Table, Timeline, WastePlan } from '@/lib/api';
import { tagine, tagineSummary } from '@/test/recipes';
import { renderApp } from '@/test/render';
import { ada, server, signedInAs } from '@/test/server';

beforeEach(() => {
  signedInAs(ada);
});
afterEach(() => {
  localStorage.clear();
});

const soup = { ...tagineSummary, slug: 'soup', title: 'Lemon soup' };

test('dinners against waste enter the plan only after a yes', async () => {
  const food = { name: 'lemon', expires_on: '2026-01-05' };
  const match = {
    recipe: tagineSummary,
    have: ['lemon'],
    missing: ['chicken'],
    staples: [],
    unchecked: [],
  };
  const plan: WastePlan = {
    ideas: [{ day: '2026-01-04', match, saves: [food] }],
    left: [{ name: 'cream', expires_on: '2026-01-04' }],
  };
  const planned: unknown[] = [];
  server.use(
    http.get('*/api/v1/me/ideas/waste', () => HttpResponse.json(plan)),
    http.get('*/api/v1/me/preferences', () => HttpResponse.json({ household_size: 3 })),
    http.post('*/api/v1/me/meal-plan/entries', async ({ request }) => {
      planned.push(await request.json());
      return HttpResponse.json({ id: 'x' }, { status: 201 });
    }),
  );
  renderApp('/waste');

  expect(await screen.findByText(/Saves lemon/)).toBeInTheDocument();
  expect(screen.getByText(/No recipe found for: cream/)).toBeInTheDocument();
  await userEvent.click(screen.getByRole('button', { name: 'Put these dinners in my week' }));
  expect(planned).toEqual([]);
  await userEvent.click(screen.getByRole('button', { name: 'Add them' }));

  expect(await screen.findByText(/these dinners are in your week/)).toBeInTheDocument();
  expect(planned).toEqual([
    { slug: 'chicken-tagine', day: '2026-01-04', slot: 'dinner', servings: 3 },
  ]);
});

test('the best purchase says what it opens', async () => {
  const items = [{ name: 'chickpeas', count: 2, recipes: [tagineSummary, soup] }];
  server.use(http.get('*/api/v1/me/ideas/next-buys', () => HttpResponse.json({ ready: 1, items })));
  renderApp('/next-buys');

  expect(await screen.findByRole('heading', { name: 'chickpeas' })).toBeInTheDocument();
  expect(screen.getByText('opens 2 recipes')).toBeInTheDocument();
  expect(screen.getByRole('link', { name: 'Lemon soup' })).toHaveAttribute('href', '/recipes/soup');
});

test('a table sends the foods of each guest, and never the names', async () => {
  let sent: Table | undefined;
  server.use(
    http.post('*/api/v1/ideas/table', async ({ request }) => {
      sent = (await request.json()) as Table;
      const conflicts = [{ guest: 1, lines: ['peanuts'] }];
      return HttpResponse.json({
        suits: [{ recipe: tagineSummary, unchecked: [], conflicts: [] }],
        almost: [{ recipe: soup, unchecked: [], conflicts }],
        left_out_groups: [],
        left_out_foods: [],
      });
    }),
  );
  renderApp('/table');

  await userEvent.click(await screen.findByRole('button', { name: 'Add a guest' }));
  const seats = screen.getAllByRole('textbox', { name: 'Name' });
  await userEvent.type(seats[1] as HTMLElement, 'Zoe');
  await userEvent.click(screen.getAllByLabelText('milk')[0] as HTMLElement);
  await userEvent.type(screen.getAllByLabelText('Other foods')[1] as HTMLElement, 'peanuts, kiwi');
  await userEvent.click(screen.getByRole('button', { name: 'Find dishes for all' }));

  expect(await screen.findByText('For Zoe, change peanuts')).toBeInTheDocument();
  expect(sent?.guests).toEqual([
    { groups: ['milk'], foods: [] },
    { groups: [], foods: ['peanuts', 'kiwi'] },
  ]);
  expect(JSON.stringify(sent)).not.toContain('Zoe');
});

test('several dishes make one plan, counted back from dinner', async () => {
  const timeline: Timeline = {
    recipes: [tagineSummary, soup],
    seconds: 5400,
    steps: [
      { ...step(0, 1), instruction: 'Brown the chicken.', starts_before: 5400, seconds: 600 },
      { ...step(1, 1), instruction: 'Warm the soup.', starts_before: 900, estimated: true },
    ],
  };
  let asked: string[] = [];
  server.use(
    http.get('*/api/v1/ideas/timeline', ({ request }) => {
      asked = new URL(request.url).searchParams.getAll('slug');
      return HttpResponse.json(timeline);
    }),
  );
  renderApp('/timeline?slug=chicken-tagine&slug=soup');

  expect(await screen.findByText(/Start at 18:00\. It takes 1 h 30 min/)).toBeInTheDocument();
  expect(asked).toEqual(['chicken-tagine', 'soup']);
  const [first, second] = screen
    .getAllByRole('listitem')
    .filter((item) => item.hasAttribute('data-hands'));
  expect(first).toHaveTextContent('18:00');
  expect(second).toHaveTextContent('19:15');
  expect(second).toHaveTextContent('about 5 min');
});

function step(dish: number, number: number) {
  return { dish, step: number, seconds: 300, hands: true, estimated: false };
}

test('a recipe shows its cousins, and what they share', async () => {
  server.use(
    http.get('*/api/v1/recipes/:slug', () => HttpResponse.json(tagine)),
    http.get('*/api/v1/recipes/:slug/cousins', () =>
      HttpResponse.json({ items: [{ recipe: soup, shared: ['lemon', 'garlic'] }] }),
    ),
    http.get('*/api/v1/me/journal', () => HttpResponse.json({ items: [], next_before: null })),
  );
  renderApp('/recipes/chicken-tagine');

  const cousins = within(await screen.findByRole('region', { name: 'Cousins around the world' }));
  expect(cousins.getByText('Shares lemon and garlic')).toBeInTheDocument();
});

test('ticked ingredients fall into the bowl, until it is full', async () => {
  server.use(http.get('*/api/v1/recipes/:slug', () => HttpResponse.json(tagine)));
  renderApp('/recipes/chicken-tagine');

  await userEvent.click(await screen.findByLabelText('Salt, to taste'));
  expect(screen.getByText('1 of 4 on the counter')).toBeInTheDocument();
  for (const box of screen.getAllByRole('checkbox', { checked: false })) await userEvent.click(box);

  expect(screen.getByText(/Everything is ready/)).toBeInTheDocument();
});
