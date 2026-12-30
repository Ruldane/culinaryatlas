import { screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { expect, test } from 'vitest';

import type { Item, Meal, PantryEntry, Preferences, Shopping } from '@/lib/api';
import { addDays, formatDay, today, weekOf } from '@/i18n/days';
import { tagine, tagineSummary } from '@/test/recipes';
import { renderApp } from '@/test/render';
import { ada, refusal, server, signedInAs } from '@/test/server';

const preferences: Preferences = {
  household_size: 3,
  excluded_groups: [],
  excluded_foods: [],
  appliances: [],
  personal_suggestions: false,
};

function item(changes: Partial<Item> & { id: string }): Item {
  const nothing = { quantity: null, unit: null, sources: [], at_home: null, bought: false };
  return { name: changes.id, ...nothing, ...changes };
}

/** Remember what the page sends. */
function listen(method: 'post' | 'patch' | 'delete', path: string, answer: () => Response) {
  const sent: unknown[] = [];
  server.use(
    http[method](`*/api/v1${path}`, async ({ request }) => {
      sent.push(method === 'delete' ? request.url : await request.json());
      return answer();
    }),
  );
  return sent;
}

test('the pantry shows what to use first, and takes a new item', async () => {
  signedInAs(ada);
  const items: PantryEntry[] = [
    {
      id: 'a',
      name: 'Cream',
      quantity: '20',
      unit: 'ml',
      expires_on: addDays(today(), -1),
      frozen: false,
    },
    { id: 'b', name: 'Milk', quantity: '1', unit: 'l', expires_on: today(), frozen: false },
    { id: 'c', name: 'Rice', quantity: null, unit: null, expires_on: null, frozen: false },
  ];
  server.use(
    http.get('*/api/v1/me/pantry/items', () => HttpResponse.json({ items, reads_photos: false })),
    http.get('*/api/v1/me/pantry/matches', () =>
      HttpResponse.json({
        items: [
          {
            recipe: tagineSummary,
            have: ['rice'],
            missing: ['lemon'],
            staples: [],
            unchecked: [],
          },
        ],
        past_date: ['Cream'],
        left_out_groups: ['fish'],
        left_out_foods: [],
      }),
    ),
  );
  const sent = listen('post', '/me/pantry/items', () =>
    HttpResponse.json({ items, reads_photos: false }),
  );
  renderApp('/pantry');

  expect(await screen.findByText(/The date was/)).toBeInTheDocument();
  expect(screen.getByText('Use it today')).toBeInTheDocument();
  expect(await screen.findByText('Missing: lemon.')).toBeInTheDocument();
  expect(screen.getByText(/Not counted, because the date is over: Cream/)).toBeInTheDocument();
  expect(screen.getByText(/Left out: fish/)).toBeInTheDocument();

  await userEvent.type(screen.getByLabelText('What is it?'), 'Lentils');
  await userEvent.type(screen.getByLabelText('How much?'), '1,5');
  await userEvent.selectOptions(screen.getByLabelText('Unit'), 'kg');
  await userEvent.click(screen.getByRole('button', { name: 'Add' }));

  await waitFor(() => {
    expect(screen.getByLabelText('What is it?')).toHaveValue('');
  });
  expect(sent).toEqual([
    { items: [{ name: 'Lentils', quantity: '1.5', unit: 'kg', expires_on: null, frozen: false }] },
  ]);
});

test('an item is corrected, and a refusal is explained', async () => {
  signedInAs(ada);
  const rice = {
    id: 'c',
    name: 'Rice',
    quantity: '1',
    unit: 'kg',
    expires_on: null,
    frozen: false,
  };
  server.use(
    http.get('*/api/v1/me/pantry/items', () =>
      HttpResponse.json({ items: [rice], reads_photos: false }),
    ),
    http.get('*/api/v1/me/pantry/matches', () =>
      HttpResponse.json({ items: [], past_date: [], left_out_groups: [], left_out_foods: [] }),
    ),
  );
  const sent = listen('patch', '/me/pantry/items/c', () => refusal(409, 'already_there'));
  renderApp('/pantry');

  await userEvent.click(await screen.findByRole('button', { name: 'Change Rice' }));
  const [, quantity] = screen.getAllByLabelText('How much?');
  if (!quantity) throw new Error('the item cannot be changed');
  await userEvent.clear(quantity);
  await userEvent.type(quantity, '800');
  await userEvent.click(screen.getByRole('button', { name: 'Save' }));

  expect(await screen.findByText(/is already there/)).toBeInTheDocument();
  expect(sent).toEqual([
    { name: 'Rice', quantity: '800', unit: 'kg', expires_on: null, frozen: false },
  ]);
});

test('the week shows its meals and becomes a shopping list', async () => {
  signedInAs(ada);
  const [monday = '', tuesday = ''] = weekOf(today());
  const meals: Meal[] = [
    { id: '1', day: monday, slot: 'dinner', servings: 3, recipe: tagineSummary },
    { id: '2', day: tuesday, slot: 'lunch', servings: null, recipe: null },
  ];
  const asked: string[] = [];
  const list: Shopping = { id: 'l1', name: 'The week', created_at: '2027-01-04', items: [] };
  server.use(
    http.get('*/api/v1/me/meal-plan', ({ request }) => {
      asked.push(new URL(request.url).search);
      return HttpResponse.json({ items: meals });
    }),
    http.get('*/api/v1/me/shopping-lists/l1', () => HttpResponse.json(list)),
  );
  const shopped = listen('post', '/me/shopping-lists/from-plan', () => HttpResponse.json(list));
  renderApp('/plan');

  const dish = await screen.findByRole('link', { name: 'Chicken tagine' });
  expect(dish).toHaveAttribute('href', '/recipes/chicken-tagine?servings=3');
  expect(screen.getByText('This recipe has been withdrawn.')).toBeInTheDocument();
  expect(screen.getAllByText('Nothing yet')).toHaveLength(5);
  const end = addDays(monday, 6);
  expect(asked).toEqual([`?start=${monday}&end=${end}`]);

  await userEvent.click(screen.getByRole('button', { name: 'Make the shopping list' }));

  expect(await screen.findByRole('heading', { name: 'The week' })).toBeInTheDocument();
  const name = `Meals of ${formatDay(monday)} to ${formatDay(end)}`;
  expect(shopped).toEqual([{ start: monday, end, name }]);
});

test('a recipe is planned for the whole table', async () => {
  signedInAs(ada);
  server.use(
    http.get('*/api/v1/recipes/chicken-tagine', () => HttpResponse.json(tagine)),
    http.get('*/api/v1/me/preferences', () => HttpResponse.json(preferences)),
    http.get('*/api/v1/me/kept/:slug', () =>
      HttpResponse.json({ favorite: false, collections: [] }),
    ),
  );
  const planned = listen('post', '/me/meal-plan/entries', () =>
    HttpResponse.json({
      id: '1',
      day: '2027-01-05',
      slot: 'dinner',
      servings: 3,
      recipe: tagineSummary,
    }),
  );
  renderApp('/recipes/chicken-tagine');

  await userEvent.click(await screen.findByText('Plan this recipe'));
  await userEvent.click(screen.getByRole('button', { name: 'Add to my meals' }));

  expect(await screen.findByText('Planned for January 5.')).toBeInTheDocument();
  expect(planned).toEqual([{ slug: 'chicken-tagine', day: today(), slot: 'dinner', servings: 3 }]);

  await userEvent.click(screen.getByRole('button', { name: 'For my table: 3' }));
  expect(screen.getByRole('group', { name: 'Servings' })).toHaveTextContent('3');
});

test('a list is ticked at once, and the tick goes back when the server refuses', async () => {
  signedInAs(ada);
  const items = [
    item({ id: 'flour', quantity: '1.1', unit: 'kg', sources: ['Pancakes', 'Bread'] }),
    item({ id: 'salt', at_home: 'staple' }),
  ];
  const list: Shopping = { id: 'l1', name: 'Market', created_at: '2027-01-04', items };
  server.use(http.get('*/api/v1/me/shopping-lists/l1', () => HttpResponse.json(list)));
  const sent = listen('patch', '/me/shopping-lists/l1/items/:id', () => refusal(409, 'unexpected'));
  renderApp('/shopping/l1');

  const toBuy = within(await screen.findByRole('region', { name: 'To buy' }));
  expect(toBuy.getByText('For Pancakes and Bread')).toBeInTheDocument();
  await userEvent.click(toBuy.getByRole('checkbox', { name: 'flour 1.1 kg' }));

  expect(await toBuy.findByRole('alert')).toBeInTheDocument();
  expect(toBuy.getByRole('checkbox', { name: 'flour 1.1 kg' })).not.toBeChecked();

  await userEvent.click(screen.getByRole('button', { name: 'Buy it: salt' }));
  expect(sent).toEqual([{ bought: true }, { at_home: null }]);
});

test('suggestions are personal only after an agreement', async () => {
  signedInAs(ada);
  const reason = { kind: 'new', name: null, because: null };
  let personal = false;
  server.use(
    http.get('*/api/v1/me/suggestions', () =>
      HttpResponse.json({
        personal,
        items: [
          {
            recipe: tagineSummary,
            reason: personal ? { kind: 'country', name: 'Morocco', because: 'Harira' } : reason,
          },
        ],
      }),
    ),
    http.patch('*/api/v1/me/preferences', async ({ request }) => {
      const change = (await request.json()) as Partial<Preferences>;
      personal = Boolean(change.personal_suggestions);
      return HttpResponse.json({ ...preferences, ...change });
    }),
  );
  renderApp('/discover');

  expect(await screen.findByText('New in the atlas')).toBeInTheDocument();
  const consent = screen.getByRole('checkbox', { name: /Choose recipes from what I keep/ });
  expect(consent).not.toBeChecked();

  await userEvent.click(consent);

  expect(await screen.findByText('From Morocco, like Harira')).toBeInTheDocument();
  expect(consent).toBeChecked();
});
