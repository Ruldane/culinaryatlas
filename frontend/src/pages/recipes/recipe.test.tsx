import { fireEvent, screen, within } from '@testing-library/react';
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

test('an unknown fact takes no place', async () => {
  await open({
    ...tagine,
    servings: null,
    total_minutes: null,
    prep_minutes: null,
    cook_minutes: null,
    difficulty: null,
  });

  for (const fact of ['Serves', 'Time', 'Difficulty']) {
    expect(screen.queryByRole('term', { name: fact })).not.toBeInTheDocument();
    expect(screen.queryByText(fact)).not.toBeInTheDocument();
  }
});

test('says which facts an AI estimated', async () => {
  await open({ ...tagine, estimated: ['servings', 'time'] });

  expect(screen.getByText('About 1 h 20 min')).toBeInTheDocument();
  expect(screen.getAllByText('Estimated by an AI')).toHaveLength(2);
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

const photo = {
  media_id: '01890000-0000-7000-8000-000000000000',
  alt_text: 'A clay pot, half open',
  rights: 'licensed' as const,
  attribution: 'Someone',
  license: 'CC BY 4.0',
  license_url: 'https://creativecommons.org/licenses/by/4.0/',
  source_url: 'https://commons.wikimedia.org/wiki/File:Tagine.jpg',
};

test('the photo of the dish is on the plate, with its credits', async () => {
  await open({ ...tagine, photo });

  const plate = screen.getByRole('img', { name: 'A clay pot, half open' });
  expect(plate.querySelector('image')).toHaveAttribute(
    'href',
    '/api/v1/media/01890000-0000-7000-8000-000000000000/large',
  );
  const credits = within(screen.getByRole('region', { name: 'Credits' }));
  expect(credits.getByText(/by Someone, under the license/)).toBeInTheDocument();
  expect(credits.getByRole('link', { name: 'Photo' })).toHaveAttribute('href', photo.source_url);
  expect(credits.getByRole('link', { name: 'CC BY 4.0' })).toBeInTheDocument();
});

test('a photo that does not load gives its place back to the drawing', async () => {
  await open({ ...tagine, photo: { ...photo, rights: 'own' } });
  const plate = screen.getByRole('img', { name: 'A clay pot, half open' });

  fireEvent.error(plate.querySelector('image') ?? plate);

  expect(screen.queryByRole('img', { name: 'A clay pot, half open' })).not.toBeInTheDocument();
  expect(screen.queryByRole('region', { name: 'Credits' })).not.toBeInTheDocument();
});

test('a recipe that does not exist is not presented as a failure', async () => {
  server.use(http.get('*/api/v1/recipes/:slug', () => refusal(404, 'not_found')));
  renderApp('/recipes/nothing');

  expect(await screen.findByText('This recipe is not in the atlas')).toBeInTheDocument();
});
