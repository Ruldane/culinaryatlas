import { screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { expect, test } from 'vitest';

import type { RecipeDetail } from '@/lib/api';
import { tagine } from '@/test/recipes';
import { renderApp } from '@/test/render';
import { refusal, server } from '@/test/server';

function open(recipe: RecipeDetail) {
  server.use(http.get('*/api/v1/recipes/:slug', () => HttpResponse.json(recipe)));
  renderApp(`/recipes/${recipe.slug}`);
  return screen.findByRole('heading', { level: 1, name: recipe.title });
}

test('shows quantities, steps in order and the facts', async () => {
  await open(tagine);

  const list = within(screen.getByRole('region', { name: 'Ingredients' }));
  expect(list.getByLabelText('1.2 kg chicken thighs')).toBeInTheDocument();
  expect(list.getByLabelText('½ preserved lemon, rinsed')).toBeInTheDocument();
  expect(list.getByLabelText('2 to 3 cloves garlic')).toBeInTheDocument();
  expect(list.getByLabelText('Salt, to taste')).toBeInTheDocument();
  const steps = within(screen.getByRole('region', { name: 'Method' })).getAllByRole('listitem');
  expect(steps.map((step) => step.textContent)).toEqual([
    expect.stringContaining('Brown the chicken.'),
    expect.stringContaining('Cover and simmer.'),
    expect.stringContaining('Taste and serve.'),
  ]);
  expect(screen.getByText('1 h 20 min')).toBeInTheDocument();
  expect(document.title).toBe('Chicken tagine · Culinary Atlas');
});

test('an ingredient can be ticked off', async () => {
  await open(tagine);
  const line = screen.getByLabelText('Salt, to taste');

  await userEvent.click(screen.getByText('Salt, to taste'));

  expect(line).toBeChecked();
});

test('says what the recipe does not give', async () => {
  await open({
    ...tagine,
    servings: null,
    total_minutes: null,
    prep_minutes: null,
    cook_minutes: null,
    difficulty: null,
  });

  expect(screen.getAllByText('Not given')).toHaveLength(2);
  expect(screen.queryByText('Difficulty')).not.toBeInTheDocument();
});

test('an AI recipe says so, and that nobody tested it', async () => {
  await open({ ...tagine, origin: 'ai' });

  expect(screen.getByText(/Written by an AI\. Nobody has tested it/)).toBeInTheDocument();
});

test('an imported recipe credits its source and its license', async () => {
  await open({
    ...tagine,
    origin: 'imported',
    source: {
      title: 'Cookbook:Tagine',
      url: 'https://en.wikibooks.org/wiki/Cookbook:Tagine',
      attribution: 'Wikibooks contributors',
      license: 'CC BY-SA 4.0',
      license_url: 'https://creativecommons.org/licenses/by-sa/4.0/',
      revision: '4412',
      retrieved_at: '2026-01-05T10:00:00Z',
      changes: 'Quantities were split.',
    },
  });

  expect(screen.getByText('Imported from Cookbook:Tagine')).toBeInTheDocument();
  const credits = within(screen.getByRole('region', { name: 'Credits' }));
  expect(credits.getByRole('link', { name: 'CC BY-SA 4.0' })).toHaveAttribute(
    'href',
    'https://creativecommons.org/licenses/by-sa/4.0/',
  );
  expect(credits.getByText(/Wikibooks contributors/)).toBeInTheDocument();
  expect(credits.getByText(/Version 4412, read on Jan 5, 2026.*split/)).toBeInTheDocument();
});

test('a recipe that does not exist is not presented as a failure', async () => {
  server.use(http.get('*/api/v1/recipes/:slug', () => refusal(404, 'not_found')));
  renderApp('/recipes/nothing');

  expect(await screen.findByText('This recipe is not in the atlas')).toBeInTheDocument();
});
