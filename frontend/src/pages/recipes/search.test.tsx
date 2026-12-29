import { screen, waitFor, within } from '@testing-library/react';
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

test('each choice counts at once, together with the others', async () => {
  const asked = answer(() => page([tagineSummary, soup]));
  renderApp('/recipes');
  await screen.findByRole('option', { name: 'Morocco' });

  await userEvent.type(screen.getByRole('searchbox'), 'chicken');
  await userEvent.click(screen.getByRole('button', { name: 'Search' }));
  await userEvent.selectOptions(screen.getByLabelText('Country'), 'Morocco');
  await userEvent.type(screen.getByLabelText('Must contain'), 'Lemon');
  await userEvent.click(screen.getByRole('button', { name: 'Add' }));
  await userEvent.click(screen.getByRole('button', { name: 'Main dishes' }));
  await userEvent.click(screen.getByRole('button', { name: /^Little work/ }));
  await userEvent.click(screen.getByRole('button', { name: 'Easy' }));
  await userEvent.selectOptions(screen.getByLabelText('Order'), 'Quickest first');

  await waitFor(() => {
    expect(asked.at(-1)).toBe(
      'query=chicken&country=MA&ingredient=Lemon&max_prep=15&difficulty=easy&course=main' +
        '&sort=quickest',
    );
  });
  expect(screen.getByText('2 recipes')).toBeInTheDocument();
  expect(screen.getByRole('button', { name: 'Filters (6)' })).toBeInTheDocument();
});

test('quick and slow replace each other, and a second press lets go', async () => {
  const asked = answer(() => page([tagineSummary]));
  renderApp('/recipes');
  const quick = await screen.findByRole('button', { name: /^Quick/ });

  await userEvent.click(quick);
  expect(quick).toHaveAttribute('aria-pressed', 'true');
  await userEvent.click(screen.getByRole('button', { name: /^Slow/ }));
  await waitFor(() => {
    expect(asked.at(-1)).toBe('min_time=120');
  });
  expect(quick).toHaveAttribute('aria-pressed', 'false');
  await userEvent.click(screen.getByRole('button', { name: /^Slow/ }));

  await waitFor(() => {
    expect(screen.queryByRole('navigation', { name: 'Active filters' })).not.toBeInTheDocument();
  });
});

test('without meat or fish leaves out every kind of both', async () => {
  const asked = answer(() => page([soup]));
  renderApp('/recipes');

  await userEvent.click(await screen.findByRole('button', { name: /^No meat or fish/ }));

  await waitFor(() => {
    expect(new URLSearchParams(asked.at(-1)).getAll('without_group')).toEqual([
      'meat',
      'pork',
      'fish',
      'crustaceans',
      'molluscs',
    ]);
  });
});

test('a card says the name first, then what it is, how long and how hard', async () => {
  answer(() => page([{ ...tagineSummary, title: 'Tonkatsu, breaded pork with cabbage' }]));
  renderApp('/recipes');

  const link = await screen.findByRole('link', { name: 'Tonkatsu, breaded pork with cabbage' });

  expect(link).toHaveTextContent(/^Tonkatsu$/);
  expect(screen.getByText('breaded pork with cabbage')).toBeInTheDocument();
  const card = within(link.closest('li') ?? document.body);
  expect(card.getByText('1 h 20 min')).toBeInTheDocument();
  expect(card.getByText('Easy')).toBeInTheDocument();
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
