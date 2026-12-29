import { screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { expect, test } from 'vitest';

import type { LittleChefs } from '@/lib/api';
import { tagine } from '@/test/recipes';
import { renderApp } from '@/test/render';
import { server } from '@/test/server';

const SHARED: LittleChefs = {
  slug: 'chicken-tagine',
  title: 'Chicken tagine',
  steps: [
    {
      position: 1,
      instruction: 'Mix the spices.',
      who: { '3-5': 'child', '6-8': 'child', '9-12': 'child' },
      dangers: [],
      jobs: ['mix'],
    },
    {
      position: 2,
      instruction: 'Simmer it.',
      who: { '3-5': 'adult', '6-8': 'adult', '9-12': 'together' },
      dangers: ['heat'],
      jobs: [],
    },
    {
      position: 3,
      instruction: 'Do the rest.',
      who: { '3-5': 'together', '6-8': 'together', '9-12': 'together' },
      dangers: [],
      jobs: [],
    },
  ],
};

test('each step says who does it, for the age that was chosen', async () => {
  server.use(
    http.get('*/api/v1/recipes/chicken-tagine', () => HttpResponse.json(tagine)),
    http.get('*/api/v1/recipes/chicken-tagine/little-chefs', () => HttpResponse.json(SHARED)),
  );
  renderApp('/little-chefs?recipe=chicken-tagine');

  expect(await screen.findByText(/^Steps for the child: 1/)).toBeInTheDocument();
  const step = (text: string) => within(screen.getByText(text).closest('li') as HTMLElement);
  expect(step('Mix the spices.').getByText('They can: mix')).toBeInTheDocument();
  expect(step('Simmer it.').getByText('For the adult')).toBeInTheDocument();
  expect(step('Simmer it.').getByText('It is on the fire.')).toBeInTheDocument();
  expect(step('Do the rest.').getByText(/stay beside them/)).toBeInTheDocument();

  await userEvent.click(screen.getByRole('radio', { name: '9 to 12' }));

  expect(step('Simmer it.').getByText('Together')).toBeInTheDocument();
  expect(screen.getByText(/Never leave a child alone/)).toBeInTheDocument();
});
