import { screen } from '@testing-library/react';
import { expect, test } from 'vitest';

import { renderApp } from '@/test/render';
import { ada, signedInAs } from '@/test/server';

test('the design system is on one page, for administrators', async () => {
  signedInAs({ ...ada, role: 'administrator' });
  renderApp('/admin/design');

  expect(await screen.findByRole('heading', { level: 1 })).toHaveTextContent('Design system');
  expect(screen.getByText('--color-ink')).toBeInTheDocument();
  expect(screen.getByRole('button', { name: 'primary' })).toBeInTheDocument();
});

test('a member does not see it', async () => {
  signedInAs(ada);
  renderApp('/admin/design');

  expect(await screen.findByRole('heading', { level: 1 })).not.toHaveTextContent('Design system');
});
