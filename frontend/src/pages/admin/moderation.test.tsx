import { screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { expect, test } from 'vitest';

import type { ActionItem, Decision, ModerationDesk } from '@/lib/api';
import { renderApp } from '@/test/render';
import { ada, server, signedInAs } from '@/test/server';

const bob = { handle: 'bob', display_name: 'Bob' };
const chief = { handle: 'chief', display_name: 'Chief' };

const hidden: ActionItem = {
  id: 'a1',
  action: 'hidden',
  target: 'comment',
  excerpt: 'You cook like a goat.',
  note: 'Against the rules',
  person: bob,
  moderator: chief,
  created_at: '2026-12-01T10:00:00Z',
  in_force: true,
};

function openDesk(start: Partial<ModerationDesk>) {
  signedInAs({ ...ada, role: 'administrator' });
  const sent: unknown[] = [];
  let desk: ModerationDesk = { reports: [], appeals: [], actions: [], ...start };
  server.use(
    http.get('*/api/v1/admin/moderation', () => HttpResponse.json(desk)),
    http.patch('*/api/v1/admin/reports/r1', async ({ request }) => {
      sent.push((await request.json()) as Decision);
      desk = { reports: [], appeals: [], actions: [hidden] };
      return new HttpResponse(null, { status: 204 });
    }),
    http.patch('*/api/v1/admin/appeals/a1', async ({ request }) => {
      sent.push(await request.json());
      return new HttpResponse(null, { status: 204 });
    }),
  );
  renderApp('/admin/moderation');
  return sent;
}

test('an administrator hides a reported comment', async () => {
  const sent = openDesk({
    reports: [
      {
        id: 'r1',
        target: 'comment',
        excerpt: 'You cook like a goat.',
        recipe_slug: 'chicken-tagine',
        person: bob,
        reporter: null,
        reason: 'harassment',
        note: '',
        created_at: '2026-12-01T10:00:00Z',
      },
    ],
  });
  const waiting = within(await screen.findByRole('region', { name: 'Waiting' }));
  expect(waiting.getByText(/By Bob, reported by someone who has left/)).toBeVisible();

  await userEvent.click(waiting.getByText('Decide'));
  await userEvent.selectOptions(waiting.getByLabelText('What to do'), 'Hide it from everyone');
  await userEvent.type(waiting.getByLabelText('Why'), 'Against the rules');
  await userEvent.click(waiting.getByRole('button', { name: 'Record the decision' }));

  expect(await waiting.findByText('Nothing is waiting.')).toBeVisible();
  expect(sent).toEqual([{ action: 'hidden', note: 'Against the rules' }]);
  expect(screen.getByRole('heading', { name: 'Comment: Hidden' })).toBeVisible();
  expect(screen.getByText('Undo')).toBeVisible();
});

test('the answer of an author is read beside the decision', async () => {
  const sent = openDesk({
    appeals: [{ decision: hidden, body: 'We are friends.', created_at: '2026-12-02T10:00:00Z' }],
  });
  const appeals = within(await screen.findByRole('region', { name: 'Answers to a decision' }));
  expect(appeals.getByText('We are friends.', { exact: false })).toBeVisible();

  await userEvent.click(appeals.getByText('Decide'));
  await userEvent.selectOptions(appeals.getByLabelText('What to do'), 'Undo the decision');
  await userEvent.type(appeals.getByLabelText('Why'), 'Understood');
  await userEvent.click(appeals.getByRole('button', { name: 'Record the decision' }));

  await expect.poll(() => sent).toEqual([{ accepted: true, note: 'Understood' }]);
});

test('a member cannot open the desk', async () => {
  signedInAs(ada);
  renderApp('/admin/moderation');

  expect(await screen.findByRole('heading', { level: 1 })).not.toHaveTextContent('Reports');
});
