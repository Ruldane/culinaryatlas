import { screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { expect, test } from 'vitest';

import type { Reminder } from '@/lib/api';
import { addDays, today } from '@/i18n/days';
import { tagineSummary } from '@/test/recipes';
import { renderApp } from '@/test/render';
import { ada, server, signedInAs } from '@/test/server';

const meal = {
  id: 'm1',
  day: addDays(today(), 1),
  slot: 'dinner' as const,
  servings: 4,
  recipe: { ...tagineSummary, slug: 'hummus', title: 'Hummus' },
};
const soak: Reminder = {
  due: today(),
  kind: 'soak',
  must: true,
  late: false,
  text: 'Soak the chickpeas overnight in cold water.',
  step: 2,
  meal,
};

const live = (...items: Reminder[]) => {
  signedInAs(ada);
  server.use(
    http.get('*/api/v1/me/reminders', ({ request }) => {
      expect(new URL(request.url).searchParams.get('today')).toBe(today());
      return HttpResponse.json({ items });
    }),
  );
};

test('tonight stands first, with the words of the recipe', async () => {
  live(soak, {
    ...soak,
    due: addDays(today(), 2),
    kind: 'thaw',
    text: 'chicken thighs',
    step: null,
  });
  renderApp('/reminders');

  const tonight = await screen.findByRole('region', { name: 'Tonight' });
  expect(within(tonight).getByText('Soak')).toBeInTheDocument();
  expect(within(tonight).getByText(/Soak the chickpeas overnight/)).toBeInTheDocument();
  expect(within(tonight).getByRole('link', { name: 'Hummus' })).toHaveAttribute(
    'href',
    '/recipes/hummus',
  );
  expect(screen.getByText(/In the fridge, never on the counter/)).toBeInTheDocument();
  expect(screen.getByRole('link', { name: 'Put them in my calendar' })).toHaveAttribute(
    'href',
    `/api/v1/me/reminders/calendar?today=${today()}&language=en`,
  );
});

test('what is late says that the meal should wait', async () => {
  live({ ...soak, late: true, due: addDays(today(), -1) });
  renderApp('/reminders');

  const late = await screen.findByRole('region', { name: 'Too late for these' });
  expect(within(late).getByText(/Move the meal/)).toBeInTheDocument();
  expect(screen.queryByRole('link', { name: 'Put them in my calendar' })).not.toBeInTheDocument();
});

test('nothing to do is good news', async () => {
  live();
  renderApp('/reminders');

  expect(await screen.findByText(/Nothing to prepare/)).toBeInTheDocument();
});

test('the week says how many things wait for tonight', async () => {
  live(soak);
  server.use(http.get('*/api/v1/me/meal-plan', () => HttpResponse.json({ items: [] })));
  renderApp('/plan');

  expect(await screen.findByRole('link', { name: 'To do tonight: 1' })).toHaveAttribute(
    'href',
    '/reminders',
  );
});

test('the pantry knows what is in the freezer', async () => {
  signedInAs(ada);
  const sent: unknown[] = [];
  const chicken = {
    ...{ id: 'c', name: 'Chicken', quantity: null, unit: null, expires_on: null },
    frozen: true,
  };
  server.use(
    http.get('*/api/v1/me/pantry/items', () =>
      HttpResponse.json({ items: [chicken], reads_photos: false }),
    ),
    http.get('*/api/v1/me/pantry/matches', () =>
      HttpResponse.json({ items: [], past_date: [], left_out_groups: [], left_out_foods: [] }),
    ),
    http.post('*/api/v1/me/pantry/items', async ({ request }) => {
      sent.push(await request.json());
      return HttpResponse.json({ items: [chicken], reads_photos: false });
    }),
  );
  renderApp('/pantry');

  expect(await screen.findByText('In the freezer')).toBeInTheDocument();
  await userEvent.type(screen.getByLabelText('What is it?'), 'Salmon');
  await userEvent.selectOptions(screen.getByLabelText('Where?'), 'Freezer');
  await userEvent.click(screen.getByRole('button', { name: 'Add' }));

  await screen.findByText('In the freezer');
  expect(sent).toEqual([{ items: [expect.objectContaining({ name: 'Salmon', frozen: true })] }]);
});
