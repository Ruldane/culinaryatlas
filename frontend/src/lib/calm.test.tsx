import { screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { afterEach, expect, test } from 'vitest';

import { renderApp } from '@/test/render';

import { isCalm, setCalm, startCalm } from './calm';

afterEach(() => {
  setCalm(false);
  localStorage.clear();
});

test('a button stops all that moves, and the choice is kept', async () => {
  renderApp('/');
  const button = await screen.findByRole('button', { name: /Calm the page/ });
  expect(button).toHaveAttribute('aria-pressed', 'false');

  await userEvent.click(button);

  expect(button).toHaveAttribute('aria-pressed', 'true');
  expect(isCalm()).toBe(true);
  document.documentElement.removeAttribute('data-calm');
  startCalm();
  expect(isCalm()).toBe(true);
});
