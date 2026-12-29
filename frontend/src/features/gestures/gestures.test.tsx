import { screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { beforeAll, expect, test } from 'vitest';

import type { Gesture } from '@/lib/api';
import { tagine } from '@/test/recipes';
import { renderApp } from '@/test/render';
import { server } from '@/test/server';

import { markGestures } from './marking';

const gesture = (id: string, name: string, words: string[]): Gesture => ({
  id,
  name,
  words,
  what: `What ${name} is.`,
  how: ['One.', 'Two.', 'Three.'],
  watch: 'It burns.',
});
const SIMMER = gesture('simmer', 'Simmer', ['simmer', 'simmering']);
const BATH = gesture('water_bath', 'Water bath', ['over simmering water']);
const POACH = gesture('poach', 'Poach', ['poach']);

beforeAll(() => {
  // jsdom has no window over the page.
  HTMLDialogElement.prototype.showModal = function open() {
    this.open = true;
  };
  HTMLDialogElement.prototype.close = function close() {
    this.open = false;
  };
});

test('the longest words win, each gesture once, and the text never changes', () => {
  const text = 'Melt over simmering water. Simmer, then simmer again. A poacher waits.';

  const parts = markGestures(text, [SIMMER, BATH, POACH]);

  expect(parts.map((part) => part.text).join('')).toBe(text);
  expect(parts.filter((part) => part.gesture)).toEqual([
    { text: 'over simmering water', gesture: 'water_bath' },
    { text: 'Simmer', gesture: 'simmer' },
  ]);
  expect(markGestures(text, [])).toEqual([{ text }]);
});

test('a word of a step opens its drawing', async () => {
  const steps = [{ ...tagine.steps[0], instruction: 'Simmer the sauce.', duration_seconds: null }];
  server.use(
    http.get('*/api/v1/recipes/chicken-tagine', () => HttpResponse.json({ ...tagine, steps })),
    http.get('*/api/v1/gestures', () => HttpResponse.json({ items: [SIMMER] })),
  );
  renderApp('/recipes/chicken-tagine');

  const word = await screen.findByRole('button', { name: 'Simmer' });
  expect(word.closest('p')).toHaveTextContent('Simmer the sauce.');
  await userEvent.click(word);

  const dialog = screen.getByRole('dialog', { name: 'Simmer' });
  expect(within(dialog).getAllByRole('listitem')).toHaveLength(3);
  await userEvent.click(within(dialog).getByRole('button', { name: 'Back to the kitchen' }));
  expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
});

test('the school shows every gesture', async () => {
  server.use(
    http.get('*/api/v1/gestures', () => HttpResponse.json({ items: [SIMMER, BATH, POACH] })),
  );
  renderApp('/school');

  await userEvent.click(await screen.findByRole('button', { name: /^Poach/ }));

  expect(screen.getByRole('dialog', { name: 'Poach' })).toHaveTextContent('It burns.');
});
