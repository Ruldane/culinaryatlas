import { screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { expect, test } from 'vitest';

import { countries } from '@/test/recipes';
import { renderApp } from '@/test/render';
import { refusal, server } from '@/test/server';

test('lists the countries by continent and says which ones are empty', async () => {
  renderApp('/atlas');

  const morocco = await screen.findByRole('link', { name: 'Morocco' });
  expect(morocco.closest('li')).toHaveTextContent('1 recipe');
  const headings = screen.getAllByRole('heading', { level: 2 });
  expect(headings.map((heading) => heading.textContent)).toEqual(['Africa', 'Europe']);
  expect(screen.getAllByText('1 place without a recipe yet')).toHaveLength(2);
});

/** The shapes load apart from the page. */
async function findOnMap(container: HTMLElement, code: string) {
  return waitFor(() => {
    const country = container.querySelector(`svg [data-code="${code}"]`);
    expect(country).toBeInTheDocument();
    return country;
  });
}

test('the map stays out of the way of the keyboard and of screen readers', async () => {
  const { container } = renderApp('/atlas');

  const morocco = await findOnMap(container, 'MA');

  expect(morocco).toHaveAttribute('tabindex', '-1');
  expect(morocco?.closest('[aria-hidden="true"]')).toBeInTheDocument();
});

test('a name points out its country on the map', async () => {
  const { container } = renderApp('/atlas');
  const morocco = await findOnMap(container, 'MA');

  await userEvent.hover(await screen.findByRole('link', { name: 'Morocco' }));

  expect(morocco).toHaveAttribute('data-active');
  expect(await findOnMap(container, 'IS')).not.toHaveAttribute('data-active');
});

test('a country shows its recipes and what they are about', async () => {
  const tagine = { kind: 'specialty', slug: 'tagine', name: 'Tagine', recipe_count: 1 };
  server.use(
    http.get('*/api/v1/countries/MA', () =>
      HttpResponse.json({ ...countries[1], terms: [tagine] }),
    ),
  );
  renderApp('/atlas/MA');

  expect(await screen.findByRole('heading', { level: 1, name: 'Morocco' })).toBeInTheDocument();
  const terms = within(screen.getByRole('navigation', { name: 'What people cook there' }));
  expect(terms.getByRole('link', { name: 'Tagine' })).toHaveAttribute(
    'href',
    '/recipes?country=MA&term=tagine',
  );
  expect(await screen.findByRole('link', { name: 'Chicken tagine' })).toBeInTheDocument();
});

test('a country without recipes says so', async () => {
  server.use(
    http.get('*/api/v1/countries/IS', () => HttpResponse.json({ ...countries[0], terms: [] })),
  );
  renderApp('/atlas/IS');

  expect(await screen.findByText('There is no recipe from Iceland yet.')).toBeInTheDocument();
  expect(screen.queryByRole('heading', { level: 2 })).not.toBeInTheDocument();
});

test('an unknown country leads back to the atlas', async () => {
  server.use(http.get('*/api/v1/countries/ZZ', () => refusal(404, 'not_found')));
  renderApp('/atlas/ZZ');

  expect(await screen.findByText('This country is not in the atlas')).toBeInTheDocument();
  expect(screen.getByRole('link', { name: 'Back to the atlas' })).toBeInTheDocument();
});
