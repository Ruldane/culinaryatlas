import { screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { expect, test } from 'vitest';

import type { MatchList, Preferences, PreferencesChange } from '@/lib/api';
import { tagine, tagineSummary } from '@/test/recipes';
import { renderApp } from '@/test/render';
import { ada, refusal, server, signedInAs } from '@/test/server';

const NOTHING: Preferences = {
  household_size: null,
  excluded_groups: [],
  excluded_foods: [],
  appliances: [],
  personal_suggestions: false,
};

function answerWith(changes: Partial<MatchList> = {}) {
  const asked: URLSearchParams[] = [];
  server.use(
    http.get('*/api/v1/matches', ({ request }) => {
      asked.push(new URL(request.url).searchParams);
      const match = {
        recipe: tagineSummary,
        have: ['chicken thighs'],
        missing: ['preserved lemon'],
        staples: ['salt'],
        unchecked: ['stock'],
      };
      return HttpResponse.json({
        items: [match],
        unknown: [],
        left_out_groups: [],
        left_out_foods: [],
        ...changes,
      });
    }),
  );
  return asked;
}

function savePreferences(saved: Preferences = NOTHING) {
  signedInAs(ada);
  const changes: PreferencesChange[] = [];
  server.use(
    http.get('*/api/v1/me/preferences', () => HttpResponse.json(saved)),
    http.patch('*/api/v1/me/preferences', async ({ request }) => {
      const change = (await request.json()) as PreferencesChange;
      changes.push(change);
      return HttpResponse.json({ ...saved, ...change });
    }),
  );
  return changes;
}

test('a visitor finds recipes for what is at hand', async () => {
  const asked = answerWith();
  renderApp('/match');

  await userEvent.type(await screen.findByLabelText('What do you have?'), 'chicken, lemon');
  await userEvent.selectOptions(screen.getByLabelText('Ready in'), '45');
  await userEvent.click(screen.getByRole('button', { name: 'Find recipes' }));

  const results = within(await screen.findByRole('region', { name: 'Recipes for what you have' }));
  expect(results.getByRole('link', { name: 'Chicken tagine' })).toBeInTheDocument();
  expect(results.getByText('Missing: preserved lemon.')).toBeInTheDocument();
  expect(results.getByText('Read the label of: stock.')).toBeInTheDocument();
  expect(asked[0]?.getAll('have')).toEqual(['chicken', 'lemon']);
  expect(asked[0]?.get('max_time')).toBe('45');
});

test('an empty question is not sent', async () => {
  const asked = answerWith();
  renderApp('/match');

  await userEvent.click(await screen.findByRole('button', { name: 'Find recipes' }));

  expect(await screen.findByText(/Write 1 to 30 ingredients/)).toBeInTheDocument();
  expect(asked).toEqual([]);
});

test('the page says when nothing fits, what is unknown and what is left out', async () => {
  answerWith({
    items: [],
    unknown: ['unobtainium'],
    left_out_groups: ['milk'],
    left_out_foods: ['coriander'],
  });
  renderApp('/match?have=unobtainium');

  expect(await screen.findByText(/Left out: milk and coriander/)).toBeInTheDocument();
  expect(screen.getByText(/We do not know: unobtainium/)).toBeInTheDocument();
  expect(screen.getByText(/without what you leave out/)).toBeInTheDocument();
});

test('a way of eating ticks its foods, and everything is saved together', async () => {
  const changes = savePreferences();
  renderApp('/preferences');

  await userEvent.click(await screen.findByRole('button', { name: 'Vegetarian' }));
  await userEvent.click(screen.getByRole('checkbox', { name: 'nuts' }));
  await userEvent.type(screen.getByLabelText('Anything else you leave out'), 'coriander, okra');
  await userEvent.type(screen.getByLabelText('People at the table'), '3');
  await userEvent.click(screen.getByRole('checkbox', { name: 'Oven' }));
  await userEvent.click(screen.getByRole('button', { name: 'Save' }));

  expect(await screen.findByText('Saved.')).toBeInTheDocument();
  expect(changes).toEqual([
    {
      excluded_groups: ['meat', 'pork', 'fish', 'crustaceans', 'molluscs', 'nuts'],
      excluded_foods: ['coriander', 'okra'],
      household_size: 3,
      appliances: ['oven'],
    },
  ]);
});

test('a refused value is explained beside its field', async () => {
  savePreferences();
  server.use(
    http.patch('*/api/v1/me/preferences', () =>
      refusal(422, 'invalid_request', ['body.excluded_foods.0']),
    ),
  );
  renderApp('/preferences');

  await userEvent.click(await screen.findByRole('button', { name: 'Save' }));

  expect(await screen.findByRole('alert')).toHaveTextContent('Check the marked fields.');
  expect(screen.getByLabelText('Anything else you leave out')).toBeInvalid();
});

test('a visitor is asked to sign in before the preferences', async () => {
  renderApp('/preferences');

  expect(await screen.findByRole('heading', { level: 1, name: 'Sign in' })).toBeInTheDocument();
});

test('a recipe warns about what the person leaves out', async () => {
  savePreferences({ ...NOTHING, excluded_groups: ['milk', 'nuts'] });
  server.use(
    http.get('*/api/v1/recipes/:slug', () =>
      HttpResponse.json({ ...tagine, contains: ['meat', 'milk'], unchecked: ['stock'] }),
    ),
    http.get('*/api/v1/me/kept/:slug', () =>
      HttpResponse.json({ favorite: false, collections: [] }),
    ),
  );
  renderApp('/recipes/chicken-tagine');

  const section = within(await screen.findByRole('region', { name: 'What is in it' }));
  expect(await section.findByText('You leave out milk, and this recipe has it.')).toBeVisible();
  expect(section.getByText('Contains meat and milk.')).toBeInTheDocument();
  expect(section.getByText('Not checked: stock. Read the label.')).toBeInTheDocument();
});
