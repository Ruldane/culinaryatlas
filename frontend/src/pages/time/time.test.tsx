import { fireEvent, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { expect, test } from 'vitest';

import type { CountryThen, FoodArrival } from '@/lib/api';
import { tagine, tagineSummary } from '@/test/recipes';
import { renderApp } from '@/test/render';
import { server } from '@/test/server';

const tomato: FoodArrival = {
  food: 'tomato',
  name: 'Tomato',
  year: 1544,
  precision: 'year',
  note: 'First written mention.',
  source_title: 'Old tomatoes',
  source_publisher: 'PeerJ',
  source_url: 'https://example.org/tomato',
};

function then(year: number): CountryThen {
  const late = year < 1544;
  return {
    country: { code: 'IT', name: 'Italy' },
    region: 'Southern Europe',
    year,
    recipe_count: 2,
    possible_count: late ? 1 : 2,
    missing: late ? [{ ...tomato, recipe_count: 1 }] : [],
    possible: [tagineSummary],
    impossible: [],
  };
}

test('the year moves the kitchen of a country', async () => {
  server.use(
    http.get('*/api/v1/countries/:code/time', ({ request }) =>
      HttpResponse.json(then(Number(new URL(request.url).searchParams.get('year')))),
    ),
  );
  renderApp('/time');

  expect(await screen.findByRole('heading', { name: 'Italy in 1400' })).toBeInTheDocument();
  expect(screen.getByText('1544')).toBeInTheDocument();
  expect(screen.getByRole('link', { name: 'Old tomatoes, PeerJ' })).toHaveAttribute(
    'href',
    tomato.source_url,
  );

  fireEvent.change(screen.getByRole('slider', { name: 'Year' }), { target: { value: '1600' } });
  expect(await screen.findByRole('heading', { name: 'Italy in 1600' })).toBeInTheDocument();
  expect(screen.getByText('No record says that a food was missing.')).toBeInTheDocument();

  await userEvent.click(screen.getByRole('button', { name: '1490' }));
  expect(await screen.findByRole('heading', { name: 'Italy in 1490' })).toBeInTheDocument();
});

test('a recipe tells the journey of its foods, with what nobody knows', async () => {
  const country = { code: 'MA', name: 'Morocco' };
  server.use(
    http.get('*/api/v1/recipes/chicken-tagine', () => HttpResponse.json(tagine)),
    http.get('*/api/v1/recipes/chicken-tagine/time', () =>
      HttpResponse.json({
        countries: [{ country, region: 'North Africa', possible_since: 1544, arrivals: [tomato] }],
        not_known: ['saffron'],
      }),
    ),
  );
  renderApp('/recipes/chicken-tagine');

  const story = await screen.findByRole('region', { name: 'The journey of its foods' });
  expect(
    within(story).getByText('Morocco: first record of the last food, 1544'),
  ).toBeInTheDocument();
  expect(within(story).getByText('saffron')).toBeInTheDocument();
});
