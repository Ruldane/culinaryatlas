import { screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { expect, test } from 'vitest';

import type { RecipeList } from '@/lib/api';
import { page, tagineSummary } from '@/test/recipes';
import { renderApp } from '@/test/render';
import { server } from '@/test/server';

/** Answer each search, and keep what was asked. */
function answer(respond: (query: URLSearchParams) => RecipeList) {
  const asked: string[] = [];
  server.use(
    http.get('*/api/v1/recipes', ({ request }) => {
      const query = new URL(request.url).searchParams;
      query.delete('limit');
      asked.push(query.toString());
      return HttpResponse.json(respond(query));
    }),
  );
  return asked;
}

const soup = { ...tagineSummary, slug: 'soup', title: 'Leek soup' };

test('sends every filter at once and says how many recipes match', async () => {
  const asked = answer(() => page([tagineSummary, soup]));
  renderApp('/recipes');
  await screen.findByRole('option', { name: 'Morocco' });

  await userEvent.type(screen.getByRole('searchbox'), 'chicken');
  await userEvent.selectOptions(screen.getByLabelText('Country'), 'Morocco');
  await userEvent.type(screen.getByLabelText('Must contain'), 'Lemon');
  await userEvent.selectOptions(screen.getByLabelText('Ready in'), '2 h or less');
  await userEvent.selectOptions(screen.getByLabelText('Difficulty'), 'Easy');
  await userEvent.click(screen.getByRole('button', { name: 'Search' }));

  expect(await screen.findByRole('link', { name: 'Remove Lemon' })).toBeInTheDocument();
  expect(asked).toEqual([
    '',
    'query=chicken&country=MA&ingredient=Lemon&max_time=120&difficulty=easy',
  ]);
  expect(screen.getByText('2 recipes')).toBeInTheDocument();
});

test('an address opens its search, and each filter can be removed', async () => {
  const asked = answer(() => page([tagineSummary]));
  renderApp('/recipes?query=stew&country=MA&ingredient=Lemon&ingredient=Salt');
  const active = within(await screen.findByRole('navigation', { name: 'Active filters' }));

  expect(await active.findByRole('link', { name: 'Remove Morocco' })).toBeInTheDocument();
  expect(screen.getByLabelText('Country')).toHaveValue('MA');
  await userEvent.click(active.getByRole('link', { name: 'Remove Lemon' }));
  await screen.findByRole('link', { name: 'Remove Salt' });

  expect(screen.queryByRole('link', { name: 'Remove Lemon' })).not.toBeInTheDocument();
  expect(asked.at(-1)).toBe('query=stew&country=MA&ingredient=Salt');
});

test('shows more recipes after the first page', async () => {
  answer((query) =>
    query.has('cursor')
      ? page([soup], { total: 2 })
      : page([tagineSummary], { total: 2, next_cursor: 'next' }),
  );
  renderApp('/recipes');

  await userEvent.click(await screen.findByRole('button', { name: 'Show more recipes' }));

  expect(await screen.findByRole('link', { name: 'Leek soup' })).toBeInTheDocument();
  expect(screen.getByRole('link', { name: 'Chicken tagine' })).toBeInTheDocument();
  expect(screen.queryByRole('button', { name: 'Show more recipes' })).not.toBeInTheDocument();
});

test('says when the words were not found as written', async () => {
  answer(() => page([tagineSummary], { approximate: true }));
  renderApp('/recipes?query=tajine');

  expect(await screen.findByText(/No recipe has these exact words/)).toBeInTheDocument();
});

test('an empty result explains itself', async () => {
  answer(() => page([]));
  renderApp('/recipes?max_time=20');

  expect(await screen.findByText('Nothing on this shelf')).toBeInTheDocument();
  expect(screen.getByText(/do not give their time are left out/)).toBeInTheDocument();
});

test('a failure of the service is not presented as an empty result', async () => {
  server.use(http.get('*/api/v1/recipes', () => HttpResponse.error()));
  renderApp('/recipes');

  expect(await screen.findByText(/cannot be reached/, {}, { timeout: 5000 })).toBeInTheDocument();
  expect(screen.queryByText('Nothing on this shelf')).not.toBeInTheDocument();
});
