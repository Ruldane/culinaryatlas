import { act, fireEvent, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { afterEach, beforeEach, expect, test, vi } from 'vitest';

import type { RecipeDetail } from '@/lib/api';
import { tagine } from '@/test/recipes';
import { renderApp } from '@/test/render';
import { server } from '@/test/server';

beforeEach(() => {
  sessionStorage.clear();
  vi.useFakeTimers({ toFake: ['Date', 'setInterval', 'clearInterval'] });
});
afterEach(() => {
  vi.useRealTimers();
});

const user = userEvent.setup();

async function cook(address = '', recipe: RecipeDetail = tagine) {
  server.use(http.get('*/api/v1/recipes/:slug', () => HttpResponse.json(recipe)));
  const view = renderApp(`/recipes/${recipe.slug}/cook${address}`);
  await screen.findByRole('heading', { level: 1, name: recipe.title });
  return view;
}

function wait(seconds: number) {
  act(() => {
    vi.advanceTimersByTime(seconds * 1000);
  });
}

const press = (name: string) => user.click(screen.getByRole('button', { name }));

test('shows one step at a time, up to the end', async () => {
  await cook();
  expect(screen.getByText('Brown the chicken.')).toBeInTheDocument();
  expect(screen.queryByText('Cover and simmer.')).not.toBeInTheDocument();

  await press('Next step');
  expect(screen.getByRole('heading', { name: 'Step 2 of 3' })).toBeInTheDocument();
  await press('Next step');
  await press('Finish');
  expect(screen.getByRole('heading', { name: 'Ready to serve' })).toBeInTheDocument();
  await press('Previous');
  expect(screen.getByText('Taste and serve.')).toBeInTheDocument();
});

test('the arrow keys change the step and stop at both ends', async () => {
  await cook();

  fireEvent.keyDown(window, { key: 'ArrowLeft' });
  expect(screen.getByText('Brown the chicken.')).toBeInTheDocument();
  fireEvent.keyDown(window, { key: 'ArrowRight' });
  expect(screen.getByText('Cover and simmer.')).toBeInTheDocument();
  // Alt and the left arrow belong to the browser.
  fireEvent.keyDown(window, { key: 'ArrowLeft', altKey: true });
  expect(screen.getByText('Cover and simmer.')).toBeInTheDocument();
  for (let press = 0; press < 5; press += 1) fireEvent.keyDown(window, { key: 'ArrowRight' });
  expect(screen.getByRole('heading', { name: 'Ready to serve' })).toBeInTheDocument();
});

test('quick presses are all counted', async () => {
  await cook();

  act(() => {
    for (let press = 0; press < 2; press += 1) {
      window.dispatchEvent(new KeyboardEvent('keydown', { key: 'ArrowRight' }));
    }
  });

  expect(await screen.findByText('Taste and serve.')).toBeInTheDocument();
});

test('a timer starts, pauses, resumes and resets', async () => {
  await cook();
  const time = screen.getByRole('timer');
  expect(time).toHaveTextContent('1:30');

  await press('Start');
  wait(30);
  expect(time).toHaveTextContent('1:00');
  await press('Pause');
  wait(100);
  expect(time).toHaveTextContent('1:00');
  await press('Resume');
  wait(1);
  expect(time).toHaveTextContent('0:59');
  await press('Reset');
  expect(time).toHaveTextContent('1:30');
});

test('a timer goes on through the other steps and says when it ends', async () => {
  await cook();
  await press('Start');
  await press('Next step');
  await press('Next step');

  wait(60);
  expect(screen.getByRole('list', { name: 'Timers' })).toHaveTextContent('Step 1 0:30');
  expect(screen.getByRole('alert')).toBeEmptyDOMElement();
  wait(31);
  expect(screen.getByRole('alert')).toHaveTextContent('Step 1: time is up');

  await press('Stop');
  expect(screen.getByRole('alert')).toBeEmptyDOMElement();
});

test('a page that was closed by the phone finds its step and its timer again', async () => {
  const { unmount } = await cook();
  await press('Start');
  unmount();
  wait(45);

  await cook('?step=2');

  expect(screen.getByText('Cover and simmer.')).toBeInTheDocument();
  expect(screen.getByRole('list', { name: 'Timers' })).toHaveTextContent('Step 1 0:45');
});

test('ignores saved timers and steps that make no sense', async () => {
  sessionStorage.setItem(
    'timers:chicken-tagine',
    '{"1":{"endsAt":"soon"},"x":{"leftMs":5},"2":null}',
  );

  await cook('?step=banana');

  expect(screen.getByText('Brown the chicken.')).toBeInTheDocument();
  expect(screen.getByRole('timer')).toHaveTextContent('1:30');
});

test('keeps the servings chosen on the recipe page', async () => {
  await cook('?servings=8');

  expect(screen.getByLabelText('2.4 kg chicken thighs')).toBeInTheDocument();
  expect(screen.getByRole('link', { name: 'Back to the recipe' })).toHaveAttribute(
    'href',
    '/recipes/chicken-tagine?servings=8',
  );
});

test('a step without a duration has no timer', async () => {
  await cook('?step=3');

  expect(screen.queryByRole('timer')).not.toBeInTheDocument();
});

test('the recipe page scales the quantities and leads to the cooking mode', async () => {
  server.use(http.get('*/api/v1/recipes/:slug', () => HttpResponse.json(tagine)));
  renderApp('/recipes/chicken-tagine');
  const list = within(await screen.findByRole('region', { name: 'Ingredients' }));

  await user.click(list.getByRole('button', { name: 'More servings' }));
  await user.click(list.getByRole('button', { name: 'More servings' }));

  expect(list.getByLabelText('1.8 kg chicken thighs')).toBeInTheDocument();
  expect(list.getByLabelText('¾ preserved lemon, rinsed')).toBeInTheDocument();
  expect(list.getByLabelText('Salt, to taste')).toBeInTheDocument();
  expect(list.getByText(/Lines without a quantity stay as they are/)).toBeInTheDocument();
  expect(screen.getByRole('link', { name: 'Start cooking' })).toHaveAttribute(
    'href',
    '/recipes/chicken-tagine/cook?servings=6',
  );
  await user.click(list.getByRole('button', { name: 'As written, for 4' }));
  expect(list.getByLabelText('1.2 kg chicken thighs')).toBeInTheDocument();
});

test('a recipe that does not say how many it serves can be multiplied', async () => {
  const recipe = { ...tagine, servings: null };
  server.use(http.get('*/api/v1/recipes/:slug', () => HttpResponse.json(recipe)));
  renderApp('/recipes/chicken-tagine');

  await user.click(await screen.findByRole('radio', { name: 'Double' }));

  expect(screen.getByLabelText('2.4 kg chicken thighs')).toBeInTheDocument();
  expect(screen.queryByRole('button', { name: 'More servings' })).not.toBeInTheDocument();
});
