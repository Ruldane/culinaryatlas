import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { createMemoryRouter } from 'react-router';
import { afterEach, beforeEach, expect, test, vi } from 'vitest';

import type { RecipeDetail, TranslatedRecipe, Translation } from '@/lib/api';
import { tagine } from '@/test/recipes';
import { renderApp } from '@/test/render';
import { server } from '@/test/server';

const FRENCH: TranslatedRecipe = {
  title: 'Tajine de poulet',
  description: 'Cuit doucement.',
  ingredients: [
    { name: 'hauts de cuisse', note: '', section: '' },
    { name: 'citron confit', note: 'rincé', section: '' },
    { name: 'ail', note: '', section: '' },
    { name: 'Sel, selon le goût', note: '', section: '' },
  ],
  steps: ['Faites dorer.', 'Laissez mijoter.', 'Goûtez et servez.'],
};

beforeEach(() => {
  localStorage.clear();
});
afterEach(() => {
  localStorage.clear();
  vi.resetModules();
});

function serve(recipe: RecipeDetail) {
  server.use(http.get('*/api/v1/recipes/chicken-tagine', () => HttpResponse.json(recipe)));
}

/** Load the whole application again, in French. */
async function renderInFrench(path: string) {
  localStorage.setItem('language', 'fr');
  vi.resetModules();
  await (await import('@/i18n')).loadTexts();
  const { App } = await import('@/app/App');
  const { routes } = await import('@/app/routes');
  render(<App router={createMemoryRouter(routes, { initialEntries: [path] })} />);
}

test('cups and Fahrenheit are converted, and the choice is remembered', async () => {
  const [first] = tagine.ingredients;
  if (!first) throw new Error('the recipe has no ingredient');
  serve({
    ...tagine,
    ingredients: [{ ...first, quantity: '2', unit: 'cup', name: 'stock' }],
    steps: [{ instruction: 'Bake at 350 °F.', duration_seconds: null }],
  });
  const { unmount } = renderApp('/recipes/chicken-tagine');
  const choice = await screen.findByRole('checkbox', { name: /Convert to grams/ });
  expect(screen.getByText('2 cups')).toBeInTheDocument();

  await userEvent.click(choice);

  expect(screen.getByText('480 ml')).toBeInTheDocument();
  expect(screen.getByText('Bake at 350 °F (175 °C).')).toBeInTheDocument();
  unmount();
  renderApp('/recipes/chicken-tagine/cook');
  expect(await screen.findByText('Bake at 350 °F (175 °C).')).toBeInTheDocument();
});

test('a translation is asked, labeled, and leaves the original one click away', async () => {
  serve(tagine);
  let state: Translation = { status: 'none', error: null, content: null, may_ask: true };
  server.use(
    http.get('*/api/v1/recipes/chicken-tagine/translations/fr', () => HttpResponse.json(state)),
    http.post('*/api/v1/recipes/chicken-tagine/translations/fr', () => {
      const queued = { ...state, status: 'queued' };
      state = { ...state, status: 'succeeded', content: FRENCH };
      return HttpResponse.json(queued, { status: 202 });
    }),
  );
  await renderInFrench('/recipes/chicken-tagine');
  expect(await screen.findByRole('heading', { name: 'Chicken tagine' })).toHaveAttribute(
    'lang',
    'en',
  );
  expect(screen.getByText(/Maroc/)).toBeInTheDocument();

  await userEvent.click(await screen.findByRole('button', { name: 'Traduire cette recette' }));

  expect(await screen.findByText(/Une IA traduit/)).toBeInTheDocument();
  expect(await screen.findByRole('heading', { name: 'Tajine de poulet' })).toHaveAttribute(
    'lang',
    'fr',
  );
  expect(screen.getByText(/Traduite par une IA/)).toBeInTheDocument();
  // The quantity stays the one of the author, written as in French.
  expect(screen.getByText('1,2 kg')).toBeInTheDocument();
  expect(screen.getByText('Sel, selon le goût')).toBeInTheDocument();

  await userEvent.click(screen.getByRole('button', { name: 'Voir l’originale' }));
  expect(screen.getByRole('heading', { name: 'Chicken tagine' })).toBeInTheDocument();
  expect(screen.getByRole('button', { name: 'Voir la traduction' })).toBeInTheDocument();
});

test('without a translation, the original is shown and named', async () => {
  serve(tagine);
  server.use(
    http.get('*/api/v1/recipes/chicken-tagine/translations/fr', () =>
      HttpResponse.json({ status: 'none', error: null, content: null, may_ask: false }),
    ),
  );
  await renderInFrench('/recipes/chicken-tagine');

  expect(await screen.findByText(/pas encore de traduction/)).toBeInTheDocument();
  expect(screen.getByRole('heading', { name: 'Chicken tagine' })).toBeInTheDocument();
});
