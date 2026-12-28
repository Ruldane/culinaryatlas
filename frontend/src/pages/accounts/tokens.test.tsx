import { screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { beforeEach, expect, test } from 'vitest';

import type { TokenItem, TokenRequest } from '@/lib/api';
import { renderApp } from '@/test/render';
import { ada, refusal, server, signedInAs } from '@/test/server';

const HOME: TokenItem = {
  id: 't1',
  name: 'Home helper',
  scopes: ['recipe:read'],
  created_at: '2026-12-01T10:00:00Z',
  expires_at: '2027-01-20T10:00:00Z',
  last_used_at: null,
};

let items: TokenItem[];

beforeEach(() => {
  items = [];
  signedInAs(ada);
  server.use(http.get('*/api/v1/me/tokens', () => HttpResponse.json({ items })));
});

test('a new token is shown once, with what it opens', async () => {
  const sent: TokenRequest[] = [];
  server.use(
    http.post('*/api/v1/me/tokens', async ({ request }) => {
      sent.push((await request.json()) as TokenRequest);
      items = [HOME];
      return HttpResponse.json({ token: 'culinary_secret', item: HOME }, { status: 201 });
    }),
  );
  renderApp('/account/tokens');

  await userEvent.type(await screen.findByLabelText('What is it for?'), 'Home helper');
  await userEvent.click(screen.getByLabelText(/Ask the assistant for me/));
  await userEvent.selectOptions(screen.getByLabelText('It works for'), '7');
  await userEvent.click(screen.getByRole('button', { name: 'Create a token' }));

  expect(await screen.findByText('culinary_secret')).toBeInTheDocument();
  expect(sent).toEqual([
    { name: 'Home helper', days: 7, scopes: ['recipe:read', 'assistant:run'] },
  ]);
  const list = within(await screen.findByRole('region', { name: 'Your tokens' }));
  expect(list.getByText(/Never used/)).toBeInTheDocument();
});

test('a refusal is explained', async () => {
  server.use(http.post('*/api/v1/me/tokens', () => refusal(409, 'too_many_tokens')));
  renderApp('/account/tokens');

  await userEvent.type(await screen.findByLabelText('What is it for?'), 'x');
  await userEvent.click(screen.getByRole('button', { name: 'Create a token' }));

  expect(await screen.findByRole('alert')).toHaveTextContent('You have 10 tokens');
});

test('a token is revoked after a second question', async () => {
  items = [HOME];
  const revoked: unknown[] = [];
  server.use(
    http.delete('*/api/v1/me/tokens/:id', ({ params }) => {
      revoked.push(params.id);
      items = [];
      return new HttpResponse(null, { status: 204 });
    }),
  );
  renderApp('/account/tokens');

  await userEvent.click(await screen.findByRole('button', { name: 'Revoke Home helper' }));
  expect(revoked).toEqual([]);
  await userEvent.click(screen.getByRole('button', { name: 'Revoke it' }));

  await expect
    .poll(() => screen.queryByRole('region', { name: 'Your tokens' }))
    .not.toBeInTheDocument();
  expect(revoked).toEqual(['t1']);
});
