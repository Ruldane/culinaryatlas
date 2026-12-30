import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { createMemoryRouter } from 'react-router';
import { expect, test, vi } from 'vitest';

import { renderApp } from '@/test/render';

import { App } from './App';
import { RouteError } from './RouteError';

test('home offers a search, the countries and the newest recipes', async () => {
  renderApp();

  expect(await screen.findByRole('heading', { level: 1 })).toHaveTextContent(
    'A cookbook laid out like an atlas.',
  );
  expect(await screen.findByRole('link', { name: 'Morocco' })).toHaveAttribute('href', '/atlas/MA');
  expect(screen.queryByRole('link', { name: 'Iceland' })).not.toBeInTheDocument();
  expect(await screen.findByRole('link', { name: 'Chicken tagine' })).toBeInTheDocument();
});

test('the search of the home page leads to the results', async () => {
  renderApp();

  await userEvent.type(await screen.findByRole('searchbox'), 'lemon{Enter}');

  expect(await screen.findByRole('heading', { level: 1, name: 'Recipes' })).toBeInTheDocument();
  expect(screen.getByRole('searchbox')).toHaveValue('lemon');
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
  expect(await screen.findByRole('heading', { level: 1, name: /^A cookbook/ })).toBeVisible();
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
