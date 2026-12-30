import { fireEvent, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { delay, http, HttpResponse } from 'msw';
import { expect, test } from 'vitest';

import type { BatchPlan, Meal, NewBatch } from '@/lib/api';
import { addDays, formatDay, today, weekOf } from '@/i18n/days';
import { tagine, tagineSummary } from '@/test/recipes';
import { renderApp } from '@/test/render';
import { ada, refusal, server, signedInAs } from '@/test/server';

const sunday = weekOf(today())[6] ?? '';
const preferences = {
  household_size: 3,
  excluded_groups: [],
  excluded_foods: [],
  personal_suggestions: false,
};

function live() {
  signedInAs(ada);
  const asked: NewBatch[] = [];
  const kept: NewBatch[] = [];
  server.use(
    http.get('*/api/v1/recipes/chicken-tagine', () => HttpResponse.json(tagine)),
    http.get('*/api/v1/me/preferences', () => HttpResponse.json(preferences)),
    http.post('*/api/v1/me/meal-plan/batches/preview', async ({ request }) => {
      const body = (await request.json()) as NewBatch;
      asked.push(body);
      const days = body.days ?? [0, 2, 4, 6].map((count) => addDays(sunday, count));
      const plan: BatchPlan = {
        dishes: [{ recipe: tagineSummary, servings: 12, fridge_days: 1, notes: ['rice'] }],
        meals: days.map((day, index) => ({
          slug: 'chicken-tagine',
          title: 'Chicken tagine',
          day,
          kept: ([null, 'fridge', 'freezer', 'freezer'] as const)[index] ?? null,
        })),
      };
      return HttpResponse.json(plan);
    }),
    http.post('*/api/v1/me/meal-plan/batches', async ({ request }) => {
      kept.push((await request.json()) as NewBatch);
      return HttpResponse.json({ items: [] }, { status: 201 });
    }),
  );
  return { asked, kept };
}

test('one pot becomes four dinners, and a day can change before it is kept', async () => {
  const { asked, kept } = live();
  renderApp('/batch?recipe=chicken-tagine');

  expect(await screen.findByText('Chicken tagine')).toBeInTheDocument();
  await userEvent.click(screen.getByRole('button', { name: 'Show me the week' }));

  const pot = await screen.findByRole('link', { name: 'Chicken tagine, for 12' });
  expect(pot).toHaveAttribute('href', '/recipes/chicken-tagine?servings=12');
  expect(screen.getByText('In the fridge')).toBeInTheDocument();
  expect(screen.getAllByText('In the freezer the same day')).toHaveLength(2);
  expect(screen.getByText(/Cooked rice waits one day/)).toBeInTheDocument();
  const wanted = {
    slugs: ['chicken-tagine'],
    cooked_on: sunday,
    slot: 'dinner',
    people: 3,
    meals: 4,
  };
  expect(asked).toEqual([wanted]);

  const days = screen.getAllByLabelText('Day of this meal, Chicken tagine');
  fireEvent.change(days[3] as HTMLElement, { target: { value: addDays(sunday, 9) } });
  expect(await screen.findByText(formatDay(addDays(sunday, 9)))).toBeInTheDocument();
  await userEvent.click(screen.getByRole('button', { name: 'Put it in my week' }));

  expect(await screen.findByText(/It is in your week/)).toBeInTheDocument();
  const moved = [0, 2, 4, 9].map((count) => addDays(sunday, count));
  expect(kept).toEqual([{ ...wanted, days: moved }]);
  expect(screen.queryByRole('button', { name: 'Put it in my week' })).not.toBeInTheDocument();
});

test('a raw dish is refused with its reason', async () => {
  live();
  server.use(
    http.post('*/api/v1/me/meal-plan/batches/preview', () => refusal(409, 'not_for_later')),
  );
  renderApp('/batch?recipe=chicken-tagine');
  await screen.findByText('Chicken tagine');
  await userEvent.click(screen.getByRole('button', { name: 'Show me the week' }));

  expect(await screen.findByRole('alert')).toHaveTextContent(/raw, or nothing heats it/);
});

test('the plan says where each portion waits', async () => {
  signedInAs(ada);
  const [monday = '', tuesday = '', wednesday = ''] = weekOf(today());
  const meal = (id: string, day: string, kept: 'fridge' | 'freezer' | null): Meal => ({
    id,
    day,
    slot: 'dinner',
    servings: 3,
    recipe: tagineSummary,
    batch: { id: 'b1', cooked_on: monday, kept, cooks: 9 },
  });
  let items = [
    meal('1', monday, null),
    meal('2', tuesday, 'fridge'),
    meal('3', wednesday, 'freezer'),
  ];
  server.use(
    http.get('*/api/v1/me/meal-plan', async () => {
      if (items.length === 0) await delay(300);
      return HttpResponse.json({ items });
    }),
    http.delete('*/api/v1/me/meal-plan/batches/b1', () => {
      items = [];
      return new HttpResponse(null, { status: 204 });
    }),
  );
  renderApp('/plan');

  expect(await screen.findByText(/^Cook for 9/)).toBeInTheDocument();
  const links = screen.getAllByRole('link', { name: 'Chicken tagine' });
  expect(links.map((link) => link.getAttribute('href'))).toEqual([
    '/recipes/chicken-tagine?servings=9',
    '/recipes/chicken-tagine?servings=3',
    '/recipes/chicken-tagine?servings=3',
  ]);
  expect(screen.getByText(`Cooked on ${formatDay(monday)}. In the freezer.`)).toBeInTheDocument();

  await userEvent.click(screen.getByRole('button', { name: 'Remove this whole cooking' }));
  const dialog = within(document.body);
  await userEvent.click(dialog.getByRole('button', { name: 'Remove them all' }));
  await waitFor(() => {
    expect(screen.getAllByText('Nothing yet')).toHaveLength(7);
  });
});
