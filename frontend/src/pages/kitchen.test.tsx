import { screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { beforeEach, expect, test } from 'vitest';

import { renderApp } from '@/test/render';
import { ada, signedInAs } from '@/test/server';

beforeEach(() => {
  localStorage.clear();
});

test('the doors of the kitchen stand in groups', async () => {
  signedInAs(ada);
  renderApp('/kitchen');

  const home = await screen.findByRole('region', { name: 'At home' });

  expect(within(home).getByRole('link', { name: 'Pantry' })).toHaveAttribute('href', '/pantry');
  expect(within(home).queryByRole('link', { name: 'Messages' })).not.toBeInTheDocument();
  expect(screen.queryByRole('region', { name: 'Administration' })).not.toBeInTheDocument();
});

test('a short list replaces the pictures, and the next visit remembers it', async () => {
  signedInAs(ada);
  const { unmount } = renderApp('/kitchen');
  const text = 'What you have at home, and what to cook with it.';
  expect(await screen.findByText(text)).toBeInTheDocument();
  expect(screen.getByRole('button', { name: 'Pictures' })).toHaveAttribute('aria-pressed', 'true');

  await userEvent.click(screen.getByRole('button', { name: 'List' }));

  expect(screen.queryByText(text)).not.toBeInTheDocument();
  expect(screen.getByRole('link', { name: 'Pantry' })).toBeInTheDocument();
  unmount();
  renderApp('/kitchen');
  expect(await screen.findByRole('button', { name: 'List' })).toHaveAttribute(
    'aria-pressed',
    'true',
  );
});
