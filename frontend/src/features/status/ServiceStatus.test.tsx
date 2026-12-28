import { screen } from '@testing-library/react';
import { delay, http, HttpResponse } from 'msw';
import { expect, test } from 'vitest';

import { renderApp } from '@/test/render';
import { server } from '@/test/server';

test('says so while it is still checking', async () => {
  server.use(http.get('*/ready', () => delay('infinite')));
  renderApp();

  expect(await screen.findByRole('status')).toHaveTextContent('Checking the service');
});

test('reports a service that is ready', async () => {
  renderApp();

  expect(await screen.findByText('Service online')).toBeInTheDocument();
});

test('reports a service that answers but is not ready', async () => {
  const report = { ready: false, checks: { database: 'unavailable', queue: 'ok' } };
  server.use(http.get('*/ready', () => HttpResponse.json(report, { status: 503 })));
  renderApp();

  expect(await screen.findByText('Service partly unavailable')).toBeInTheDocument();
});

test.each([
  ['the network fails', () => HttpResponse.error()],
  ['the server crashes', () => new HttpResponse('oops', { status: 500 })],
])('reports a service that cannot be reached when %s', async (_, answer) => {
  server.use(http.get('*/ready', answer));
  renderApp();

  expect(await screen.findByText('Service unreachable')).toBeInTheDocument();
});
