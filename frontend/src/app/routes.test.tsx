import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { createMemoryRouter } from 'react-router';
import { expect, test, vi } from 'vitest';

import { renderApp } from '@/test/render';

import { App } from './App';
import { RouteError } from './RouteError';

test('home presents the project and says plainly that nothing is open yet', async () => {
  renderApp();

  expect(await screen.findByRole('heading', { level: 1 })).toHaveTextContent(
    'A cookbook laid out like an atlas.',
  );
  expect(screen.getByText(/no recipes to browse yet/i)).toBeInTheDocument();
  expect(screen.queryByRole('textbox')).not.toBeInTheDocument();
});

test('offers a way to skip to the content', async () => {
  renderApp();

  const link = await screen.findByRole('link', { name: 'Skip to content' });
  expect(link).toHaveAttribute('href', `#${screen.getByRole('main').id}`);
});

test('an unknown address leads back home', async () => {
  renderApp('/no/such/page');

  expect(await screen.findByRole('heading', { level: 1 })).toHaveTextContent('Off the map');
  await userEvent.click(screen.getByRole('link', { name: 'Back to the home page' }));
  expect(screen.getByRole('heading', { level: 1 })).toHaveTextContent('A cookbook');
});

test('a page that crashes shows a message without the technical cause', async () => {
  vi.spyOn(console, 'error').mockImplementation(() => undefined);
  function Broken(): never {
    throw new Error('secret detail');
  }
  const routes = [{ path: '/', element: <Broken />, errorElement: <RouteError /> }];
  render(<App router={createMemoryRouter(routes)} />);

  expect(await screen.findByRole('heading', { level: 1 })).toHaveTextContent(
    'This page could not be shown',
  );
  expect(screen.queryByText(/secret detail/)).not.toBeInTheDocument();
});
