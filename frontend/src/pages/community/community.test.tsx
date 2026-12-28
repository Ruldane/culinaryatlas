import { screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { expect, test } from 'vitest';

import type { CommentItem, CommunityChoices, Relation } from '@/lib/api';
import { tagine, tagineSummary } from '@/test/recipes';
import { renderApp } from '@/test/render';
import { ada, refusal, server, signedInAs } from '@/test/server';

const bob = { handle: 'bob', display_name: 'Bob' };
const nothing = () => new HttpResponse(null, { status: 204 });

const comment: CommentItem = {
  id: 'c1',
  author: bob,
  body: 'Good <b>with</b> cumin.',
  created_at: '2026-12-01T10:00:00Z',
  edited_at: null,
  mine: false,
};

function openCook(start: Partial<Relation> = {}) {
  let relation: Relation = {
    myself: false,
    following: false,
    blocked: false,
    may_write: false,
    ...start,
  };
  server.use(
    http.get('*/api/v1/profiles/bob', () =>
      HttpResponse.json({
        ...bob,
        biography: '',
        follower_count: relation.following ? 1 : 0,
        recipe_count: 1,
      }),
    ),
    http.get('*/api/v1/profiles/bob/relation', () => HttpResponse.json(relation)),
    http.put('*/api/v1/profiles/bob/follow', () => {
      relation = { ...relation, following: true, may_write: true };
      return nothing();
    }),
    http.put('*/api/v1/me/blocks/bob', () => {
      relation = { myself: false, following: false, blocked: true, may_write: false };
      return nothing();
    }),
  );
  renderApp('/cooks/bob');
}

test('a person follows a cook and may then write', async () => {
  signedInAs(ada);
  openCook();
  expect(await screen.findByText('0 followers')).toBeVisible();
  expect(screen.queryByRole('link', { name: 'Write a message' })).not.toBeInTheDocument();

  await userEvent.click(await screen.findByRole('button', { name: 'Follow' }));

  expect(await screen.findByRole('button', { name: 'Following' })).toHaveAttribute(
    'aria-pressed',
    'true',
  );
  expect(screen.getByRole('link', { name: 'Write a message' })).toHaveAttribute(
    'href',
    '/messages/bob',
  );
  expect(await screen.findByText('1 follower')).toBeVisible();
  expect(screen.getByRole('link', { name: 'Chicken tagine' })).toBeVisible();
});

test('blocking asks once more', async () => {
  signedInAs(ada);
  openCook({ following: true });

  await userEvent.click(await screen.findByRole('button', { name: 'Block' }));
  await userEvent.click(screen.getByRole('button', { name: 'Block this person' }));

  expect(await screen.findByText('You have blocked this person.')).toBeVisible();
  expect(screen.getByRole('button', { name: 'Unblock' })).toBeVisible();
});

test('a visitor sees a cook without any action', async () => {
  openCook();

  expect(await screen.findByRole('link', { name: 'Chicken tagine' })).toBeVisible();
  expect(screen.queryByRole('button', { name: 'Follow' })).not.toBeInTheDocument();
});

test('a comment is shown as text, and a visitor is invited to sign in', async () => {
  server.use(
    http.get('*/api/v1/recipes/:slug', () => HttpResponse.json(tagine)),
    http.get('*/api/v1/recipes/:slug/comments', () =>
      HttpResponse.json({ items: [comment], next_cursor: null }),
    ),
  );
  renderApp('/recipes/chicken-tagine');

  const comments = await screen.findByRole('region', { name: 'Comments' });
  expect(await within(comments).findByText('Good <b>with</b> cumin.')).toBeVisible();
  expect(within(comments).getByRole('link', { name: 'Sign in to say something' })).toBeVisible();
  expect(within(comments).queryByText('Report')).not.toBeInTheDocument();
});

test('a person publishes, changes and deletes a comment', async () => {
  signedInAs(ada);
  let items: CommentItem[] = [];
  server.use(
    http.get('*/api/v1/recipes/:slug', () => HttpResponse.json(tagine)),
    http.get('*/api/v1/me/kept/:slug', () =>
      HttpResponse.json({ favorite: false, collections: [] }),
    ),
    http.get('*/api/v1/recipes/:slug/comments', () =>
      HttpResponse.json({ items, next_cursor: null }),
    ),
    http.post('*/api/v1/recipes/:slug/comments', async ({ request }) => {
      const { body } = (await request.json()) as { body: string };
      items = [{ ...comment, body, mine: true }];
      return HttpResponse.json(items[0], { status: 201 });
    }),
    http.patch('*/api/v1/comments/c1', async ({ request }) => {
      const { body } = (await request.json()) as { body: string };
      items = [{ ...comment, body, mine: true, edited_at: '2026-12-02T10:00:00Z' }];
      return HttpResponse.json(items[0]);
    }),
    http.delete('*/api/v1/comments/c1', () => {
      items = [];
      return nothing();
    }),
  );
  renderApp('/recipes/chicken-tagine');
  const comments = within(await screen.findByRole('region', { name: 'Comments' }));

  await userEvent.type(
    await comments.findByLabelText('What would you tell the next cook?'),
    'Add mint.',
  );
  await userEvent.click(comments.getByRole('button', { name: 'Publish' }));
  const line = within(await comments.findByRole('listitem'));
  expect(line.getByText('Add mint.')).toBeVisible();
  expect(comments.getByLabelText('What would you tell the next cook?')).toHaveValue('');

  await userEvent.click(line.getByRole('button', { name: 'Change' }));
  const box = line.getByLabelText('What would you tell the next cook?');
  await userEvent.clear(box);
  await userEvent.type(box, 'Add more mint.');
  await userEvent.click(line.getByRole('button', { name: 'Save' }));
  expect(await line.findByText('Add more mint.')).toBeVisible();
  expect(line.getByText(/changed/)).toBeVisible();

  await userEvent.click(line.getByRole('button', { name: 'Delete' }));
  await userEvent.click(line.getByRole('button', { name: 'Delete' }));
  expect(await comments.findByText('Nobody has said anything yet.')).toBeVisible();
});

test('the feed names the cook of each recipe', async () => {
  signedInAs(ada);
  server.use(
    http.get('*/api/v1/me/feed', () =>
      HttpResponse.json({ items: [{ recipe: tagineSummary, author: bob }], next_cursor: null }),
    ),
    http.get('*/api/v1/me/following', () => HttpResponse.json({ items: [bob] })),
  );
  renderApp('/feed');

  expect(await screen.findByRole('link', { name: 'Chicken tagine' })).toBeVisible();
  expect(screen.getByRole('link', { name: 'By Bob' })).toHaveAttribute('href', '/cooks/bob');
});

test('news are counted in the header, and seeing them is reading them', async () => {
  signedInAs(ada);
  let count = 2;
  const item = { id: 'n1', recipe: null, created_at: '2026-12-01T10:00:00Z', read: false };
  server.use(
    http.get('*/api/v1/me/notifications/unread', () => HttpResponse.json({ count })),
    http.get('*/api/v1/me/notifications', () =>
      HttpResponse.json({
        items: [
          { ...item, kind: 'message', actor: bob },
          { ...item, id: 'n2', kind: 'returned', actor: null, recipe: { id: 'r1', slug: null } },
        ],
        next_cursor: null,
      }),
    ),
    http.post('*/api/v1/me/notifications/read', () => {
      count = 0;
      return nothing();
    }),
  );
  renderApp('/kitchen');

  await userEvent.click(await screen.findByRole('link', { name: 'News, 2 unread' }));

  expect(await screen.findByRole('link', { name: 'Bob wrote to you.' })).toHaveAttribute(
    'href',
    '/messages/bob',
  );
  expect(
    screen.getByRole('link', { name: 'One of your recipes came back with a note.' }),
  ).toHaveAttribute('href', '/studio/r1');
  expect(await screen.findByRole('link', { name: 'News' })).toBeVisible();
});

test('a person decides who writes and what is told', async () => {
  signedInAs(ada);
  let choices: CommunityChoices = { messages_from: 'nobody', muted: [] };
  server.use(
    http.get('*/api/v1/me/community', () => HttpResponse.json(choices)),
    http.get('*/api/v1/me/blocks', () => HttpResponse.json({ items: [bob] })),
    http.patch('*/api/v1/me/community', async ({ request }) => {
      choices = (await request.json()) as CommunityChoices;
      return HttpResponse.json(choices);
    }),
  );
  renderApp('/account/community');

  const writers = await screen.findByLabelText('Who can write to me');
  expect(writers).toHaveValue('nobody');
  await userEvent.selectOptions(writers, 'The people who follow me');
  await userEvent.click(screen.getByLabelText('New followers'));
  await userEvent.click(screen.getByRole('button', { name: 'Save' }));

  await waitFor(() => {
    expect(choices).toEqual({ messages_from: 'followers', muted: ['follow'] });
  });
  expect(screen.getByRole('button', { name: 'Unblock Bob' })).toBeVisible();
});

test('a refused report is explained', async () => {
  signedInAs(ada);
  openCook();
  server.use(http.post('*/api/v1/reports', () => refusal(409, 'own_words')));

  await userEvent.click(await screen.findByText('Report'));
  await userEvent.click(screen.getByRole('button', { name: 'Send to an administrator' }));

  expect(await screen.findByRole('alert')).toHaveTextContent('These are your own words');
});
