import { screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { expect, test } from 'vitest';

import type { ConversationPage } from '@/lib/api';
import { renderApp } from '@/test/render';
import { ada, refusal, server, signedInAs } from '@/test/server';

const bob = { handle: 'bob', display_name: 'Bob' };
const hello = { id: 'm1', mine: false, body: 'Hello', created_at: '2026-12-01T10:00:00Z' };

function openConversation(changes: Partial<ConversationPage> = {}) {
  signedInAs(ada);
  const page = {
    person: bob,
    may_write: true,
    messages: [hello],
    next_cursor: null,
    ...changes,
  };
  const keys: string[] = [];
  server.use(
    http.get('*/api/v1/conversations/bob', () => HttpResponse.json(page)),
    http.post('*/api/v1/conversations/bob/read', () => new HttpResponse(null, { status: 204 })),
    http.post('*/api/v1/conversations/bob/messages', async ({ request }) => {
      keys.push(request.headers.get('Idempotency-Key') ?? '');
      if (keys.length === 1) return refusal(500, 'internal_error');
      const { body } = (await request.json()) as { body: string };
      const message = { ...hello, id: 'm2', mine: true, body };
      page.messages = [message, ...page.messages];
      return HttpResponse.json(message, { status: 201 });
    }),
  );
  renderApp('/messages/bob');
  return keys;
}

test('the list shows who wrote and how much is new', async () => {
  signedInAs(ada);
  server.use(
    http.get('*/api/v1/conversations', () =>
      HttpResponse.json({
        items: [{ person: bob, updated_at: '2026-12-01T10:00:00Z', unread: 2 }],
      }),
    ),
  );
  renderApp('/messages');

  expect(await screen.findByRole('link', { name: 'Bob' })).toHaveAttribute('href', '/messages/bob');
  expect(screen.getByText('2 new')).toBeVisible();
});

test('a message sent again after a failure keeps its key', async () => {
  const keys = openConversation();
  await userEvent.type(await screen.findByLabelText('Your message'), 'Which lentils?');

  await userEvent.click(screen.getByRole('button', { name: 'Send' }));
  expect(await screen.findByRole('alert')).toBeVisible();
  await userEvent.click(screen.getByRole('button', { name: 'Send' }));

  const messages = screen.getByRole('list', { name: 'Messages with Bob' });
  expect(await within(messages).findByText('Which lentils?')).toBeVisible();
  // The latest is at the bottom.
  expect(within(messages).getAllByRole('listitem')[1]).toHaveTextContent('Which lentils?');
  expect(keys[0]).toMatch(/^[0-9a-f-]{36}$/);
  expect(keys[1]).toBe(keys[0]);
  expect(screen.getByLabelText('Your message')).toHaveValue('');
});

test('a closed conversation stays readable', async () => {
  openConversation({ may_write: false, messages: [{ ...hello, body: null }] });

  expect(await screen.findByText('You cannot write to this person now.')).toBeVisible();
  expect(screen.getByText('This message was removed.')).toBeVisible();
  expect(screen.queryByLabelText('Your message')).not.toBeInTheDocument();
});
