import { screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { beforeEach, expect, test } from 'vitest';

import type { JournalEntry, KitchenHelp, Passport } from '@/lib/api';
import { tagine, tagineSummary } from '@/test/recipes';
import { renderApp } from '@/test/render';
import { ada, server, signedInAs } from '@/test/server';

const meal: JournalEntry = {
  id: 'm1',
  title: 'Chicken tagine',
  cooked_on: '2026-01-02',
  rating: 4,
  note: 'A bit salty.',
  next_time: 'Half the salt.',
  recipe: tagineSummary,
};

beforeEach(() => {
  signedInAs(ada);
});

test('a cooked dish is written down from its recipe, which recalls the last time', async () => {
  const written: unknown[] = [];
  server.use(
    http.get('*/api/v1/recipes/:slug', () => HttpResponse.json(tagine)),
    http.get('*/api/v1/me/journal', () => HttpResponse.json({ items: [meal], next_before: null })),
    http.post('*/api/v1/me/journal', async ({ request }) => {
      written.push(await request.json());
      return HttpResponse.json(meal, { status: 201 });
    }),
  );
  renderApp('/recipes/chicken-tagine');

  expect(await screen.findByText('Next time: Half the salt.')).toBeInTheDocument();
  await userEvent.click(screen.getByText('I cooked it'));
  await userEvent.selectOptions(screen.getByLabelText('How was it?'), 'Very good');
  await userEvent.type(screen.getByLabelText('What happened?'), 'Perfect.');
  await userEvent.click(screen.getByRole('button', { name: 'Write it down' }));

  expect(await screen.findByText(/Written down/)).toBeInTheDocument();
  expect(written).toEqual([
    expect.objectContaining({ slug: 'chicken-tagine', rating: 4, note: 'Perfect.' }),
  ]);
});

test('the journal shows, changes and deletes a meal', async () => {
  const calls: unknown[] = [];
  let items = [meal];
  server.use(
    http.get('*/api/v1/me/journal', () => HttpResponse.json({ items, next_before: null })),
    http.patch('*/api/v1/me/journal/m1', async ({ request }) => {
      calls.push(await request.json());
      return HttpResponse.json(meal);
    }),
    http.delete('*/api/v1/me/journal/m1', () => {
      items = [];
      return new HttpResponse(null, { status: 204 });
    }),
  );
  renderApp('/journal');

  expect(await screen.findByRole('img', { name: '4 of 5' })).toBeInTheDocument();
  await userEvent.click(screen.getByRole('button', { name: 'Change' }));
  await userEvent.selectOptions(screen.getByLabelText('How was it?'), 'No rating');
  await userEvent.click(screen.getByRole('button', { name: 'Save' }));
  await userEvent.click(await screen.findByRole('button', { name: 'Delete' }));
  await userEvent.click(screen.getByRole('button', { name: 'Delete it' }));

  expect(await screen.findByText(/Nothing yet/)).toBeInTheDocument();
  expect(calls).toEqual([expect.objectContaining({ rating: null, note: 'A bit salty.' })]);
});

test('the passport has a stamp for each country, and says what is left', async () => {
  const passport: Passport = {
    stamps: [
      {
        code: 'MA',
        name: 'Morocco',
        continent: 'Africa',
        times: 2,
        first_on: '2026-01-02',
        dishes: ['Chicken tagine'],
      },
    ],
    continents: [{ name: 'Africa', cooked: 1, total: 54 }],
    next: [tagineSummary],
  };
  server.use(http.get('*/api/v1/me/passport', () => HttpResponse.json(passport)));
  renderApp('/passport');

  const stamps = within(await screen.findByRole('region', { name: 'Stamps' }));
  expect(stamps.getByRole('link', { name: /Morocco.*2 times/ })).toHaveAttribute(
    'href',
    '/atlas/MA',
  );
  expect(screen.getByText('1 of 54 countries')).toBeInTheDocument();
});

const kept: KitchenHelp = {
  id: 'h1',
  kind: 'story',
  status: 'succeeded',
  error: null,
  rescue: null,
  saved_recipe_id: null,
  kept: {
    recipe: {
      title: 'Lentils of Nonna',
      description: 'Slow lentils.',
      ingredients: [{ quantity: '200', unit: 'g', name: 'lentils' }],
      steps: [{ instruction: 'Simmer until it smells good.' }],
    },
    doubts: ['How long do they simmer?'],
    original: 'A handful of lentils',
    notes: ['health'],
  },
};

test('a told recipe comes back with its doubts, and is saved as a draft', async () => {
  server.use(
    http.post('*/api/v1/assistant/told-recipes', () =>
      HttpResponse.json({ ...kept, status: 'queued', kept: null }, { status: 202 }),
    ),
    http.get('*/api/v1/assistant/kitchen-help/h1', () => HttpResponse.json(kept)),
    http.post('*/api/v1/assistant/kitchen-help/h1/save', () =>
      HttpResponse.json({ recipe_id: 'r9' }),
    ),
  );
  renderApp('/family');

  await userEvent.type(
    await screen.findByLabelText('The recipe, in your words'),
    'A handful of lentils, until it smells good.',
  );
  await userEvent.click(screen.getByRole('button', { name: 'Turn it into a recipe' }));
  const card = await screen.findByRole('article', { name: 'Lentils of Nonna' });
  expect(within(card).getByText('How long do they simmer?')).toBeInTheDocument();
  await userEvent.click(within(card).getByRole('button', { name: 'Save it in my recipes' }));

  expect(await screen.findByRole('link', { name: /Open it, correct it/ })).toHaveAttribute(
    'href',
    '/studio/r9',
  );
});

test('a card that cannot be read says why', async () => {
  const failed = { ...kept, kind: 'photo', status: 'failed', kept: null, error: 'budget_spent' };
  server.use(
    http.post('*/api/v1/assistant/family-recipes', () =>
      HttpResponse.json(failed, { status: 202 }),
    ),
    http.get('*/api/v1/assistant/kitchen-help/h1', () => HttpResponse.json(failed)),
  );
  renderApp('/family');

  const photo = new File(['card'], 'card.jpg', { type: 'image/jpeg' });
  await userEvent.upload(await screen.findByLabelText('Choose a photo of the card'), photo);

  expect(await screen.findByRole('alert')).toHaveTextContent('Come back tomorrow');
});

test('in the cooking mode, a dish that goes wrong gets help for this step', async () => {
  let trouble: unknown;
  server.use(
    http.get('*/api/v1/recipes/:slug', () => HttpResponse.json(tagine)),
    http.post('*/api/v1/assistant/rescues', async ({ request }) => {
      trouble = await request.json();
      return HttpResponse.json({ ...kept, kind: 'rescue', status: 'queued' }, { status: 202 });
    }),
    http.get('*/api/v1/assistant/kitchen-help/h1', () =>
      HttpResponse.json({
        ...kept,
        kind: 'rescue',
        kept: null,
        rescue: {
          throw_away: true,
          message: 'Burnt all the way through.',
          now: ['Turn off the heat.'],
          next_time: 'Lower heat.',
          notes: [],
        },
      }),
    ),
  );
  renderApp('/recipes/chicken-tagine/cook?step=2');

  await userEvent.click(await screen.findByText('Something went wrong?'));
  await userEvent.type(screen.getByLabelText('What happened?'), 'All black');
  await userEvent.click(screen.getByRole('button', { name: 'Help me save it' }));

  expect(await screen.findByText('Do not eat it.')).toBeInTheDocument();
  expect(screen.getByText('Turn off the heat.')).toBeInTheDocument();
  expect(trouble).toEqual({ slug: 'chicken-tagine', step: 2, problem: 'All black' });
});

test('food that nobody should eat comes with a reason, even without a model', async () => {
  const spoiled = { throw_away: true, message: '', now: [], next_time: '', notes: [] };
  const help = { ...kept, kind: 'rescue', kept: null, rescue: spoiled };
  server.use(
    http.get('*/api/v1/recipes/:slug', () => HttpResponse.json(tagine)),
    http.post('*/api/v1/assistant/rescues', () => HttpResponse.json(help, { status: 202 })),
    http.get('*/api/v1/assistant/kitchen-help/h1', () => HttpResponse.json(help)),
  );
  renderApp('/recipes/chicken-tagine/cook?step=2');

  await userEvent.click(await screen.findByText('Something went wrong?'));
  await userEvent.type(screen.getByLabelText('What happened?'), 'Left out all night');
  await userEvent.click(screen.getByRole('button', { name: 'Help me save it' }));

  expect(await screen.findByText(/Cooking it again does not make it safe/)).toBeInTheDocument();
});
