import { screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { expect, test } from 'vitest';

import { renderApp } from '@/test/render';

test('every page leads to the privacy page and to the rules, marked as drafts', async () => {
  renderApp('/');

  await userEvent.click(await screen.findByRole('link', { name: 'Privacy' }));
  expect(await screen.findByRole('heading', { level: 1, name: 'Privacy' })).toBeVisible();
  expect(screen.getByText(/^Draft\./)).toBeVisible();
  expect(screen.getByRole('link', { name: 'Copy or delete my data' })).toBeVisible();

  await userEvent.click(screen.getByRole('link', { name: 'House rules' }));
  expect(await screen.findByRole('heading', { name: 'With food' })).toBeVisible();
  expect(screen.getByRole('link', { name: 'Read the licenses' })).toHaveAttribute(
    'href',
    '/licenses.txt',
  );
  expect(screen.getByText(/^Draft\./)).toBeVisible();
});
