import { screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { expect, test } from 'vitest';

import type { FoodPhoto, FoundFood } from '@/lib/api';
import { renderApp } from '@/test/render';
import { ada, server, signedInAs } from '@/test/server';

const FOODS: FoundFood[] = [
  { name: 'egg', quantity: '6', unit: null, sure: true },
  { name: 'cream', quantity: null, unit: null, sure: false },
];

function pantry(reads_photos = true) {
  signedInAs(ada);
  server.use(
    http.get('*/api/v1/me/pantry/items', () => HttpResponse.json({ items: [], reads_photos })),
    http.get('*/api/v1/me/pantry/matches', () =>
      HttpResponse.json({ items: [], past_date: [], left_out_groups: [], left_out_foods: [] }),
    ),
  );
}

function answer(...states: Partial<FoodPhoto>[]) {
  const photo: FoodPhoto = { id: 'p1', status: 'queued', foods: [], error: null };
  server.use(
    http.post('*/api/v1/assistant/ingredient-images', () =>
      HttpResponse.json(photo, { status: 202 }),
    ),
    http.get('*/api/v1/assistant/ingredient-images/p1', () =>
      HttpResponse.json({ ...photo, ...(states.length > 1 ? states.shift() : states[0]) }),
    ),
  );
}

async function choosePhoto(label = 'Choose or take a photo') {
  const file = new File(['pixels'], 'shelf.jpg', { type: 'image/jpeg' });
  await userEvent.upload(await screen.findByLabelText(label), file);
}

test('foods are corrected and confirmed before they enter the pantry', async () => {
  pantry();
  answer({ status: 'running' }, { status: 'succeeded', foods: FOODS });
  const sent: unknown[] = [];
  server.use(
    http.post('*/api/v1/me/pantry/items', async ({ request }) => {
      sent.push(await request.json());
      return HttpResponse.json({ items: [], reads_photos: true }, { status: 201 });
    }),
  );
  renderApp('/pantry/photo');
  expect(await screen.findByText(/then deleted from this site/)).toBeInTheDocument();

  await choosePhoto();

  expect(await screen.findByText(/Reading the photo/)).toBeInTheDocument();
  expect(await screen.findByRole('checkbox', { name: 'Add egg' })).toBeChecked();
  expect(screen.getByRole('checkbox', { name: /Add cream/ })).not.toBeChecked();
  expect(screen.getByText('Not sure')).toBeInTheDocument();
  const [name] = screen.getAllByLabelText('Name');
  if (!name) throw new Error('the name cannot be corrected');
  await userEvent.clear(name);
  await userEvent.type(name, 'duck egg');
  await userEvent.click(screen.getByRole('button', { name: 'Add what is ticked' }));

  expect(await screen.findByRole('heading', { name: 'Pantry' })).toBeInTheDocument();
  expect(sent).toEqual([{ items: [{ name: 'duck egg', quantity: '6', unit: null }] }]);
});

test('a photo that cannot be read leaves another try', async () => {
  pantry();
  answer({ status: 'failed', error: 'budget_spent' });
  renderApp('/pantry/photo');

  await choosePhoto();

  expect(await screen.findByRole('alert')).toHaveTextContent('Come back tomorrow');
  expect(screen.getByLabelText('Use another photo')).toBeInTheDocument();
});

test('without a model, the page says so', async () => {
  pantry(false);
  renderApp('/pantry/photo');

  expect(await screen.findByText(/Photos are not open to you yet/)).toBeInTheDocument();
  expect(screen.queryByLabelText('Choose or take a photo')).not.toBeInTheDocument();
});
