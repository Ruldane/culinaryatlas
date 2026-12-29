import { screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { expect, test } from 'vitest';

import type { OpenPostcard } from '@/lib/api';
import { tagine, tagineSummary } from '@/test/recipes';
import { renderApp } from '@/test/render';
import { ada, refusal, server, signedInAs } from '@/test/server';

const card: OpenPostcard = {
  to: 'Rose',
  words: 'The market smells of cumin.',
  signature: 'Ada',
  country: { code: 'MA', name: 'Morocco' },
  recipe: tagineSummary,
  written_at: '2026-12-29T10:00:00Z',
};

test('the card grows under the pen, then gives its link', async () => {
  signedInAs(ada);
  const asked: unknown[] = [];
  server.use(
    http.get('*/api/v1/recipes/chicken-tagine', () => HttpResponse.json(tagine)),
    http.post('*/api/v1/me/postcards', async ({ request }) => {
      asked.push(await request.json());
      const postcard = { ...card, id: 'p1', opened_at: null };
      return HttpResponse.json({ postcard, secret: 's3cret' }, { status: 201 });
    }),
  );
  renderApp('/postcards?recipe=chicken-tagine');

  await userEvent.type(await screen.findByLabelText('For whom? A first name'), 'Rose');
  await userEvent.type(screen.getByLabelText('Your words'), card.words);
  const preview = screen.getByRole('region', { name: 'Your card' });
  expect(within(preview).getByText(card.words)).toBeInTheDocument();
  await userEvent.click(screen.getByRole('button', { name: 'Seal the card' }));

  expect(await screen.findByText(/\/card#token=s3cret$/)).toBeInTheDocument();
  expect(asked).toEqual([
    { slug: 'chicken-tagine', to: 'Rose', words: card.words, signature: 'Ada' },
  ]);
});

test('a visit does not open the card, the button does', async () => {
  let opened = 0;
  server.use(
    http.post('*/api/v1/postcards/open', ({ request }) => {
      opened += 1;
      expect(request.headers.get('X-Link-Secret')).toBe('s3cret');
      return HttpResponse.json(card);
    }),
    http.post('*/api/v1/postcards/throw-away', () => new HttpResponse(null, { status: 204 })),
  );
  renderApp('/card#token=s3cret');

  const button = await screen.findByRole('button', { name: 'Open the card' });
  expect(opened).toBe(0);
  await userEvent.click(button);

  expect(await screen.findByText(card.words)).toBeInTheDocument();
  expect(screen.getByRole('link', { name: 'Cook this dish' })).toHaveAttribute(
    'href',
    '/recipes/chicken-tagine',
  );
  await userEvent.click(screen.getByRole('button', { name: 'Throw the card away' }));
  await userEvent.click(screen.getByRole('button', { name: 'Throw the card away' }));
  expect(await screen.findByText(/deleted from the site/)).toBeInTheDocument();
});

test('an old link says that no card is there', async () => {
  server.use(http.post('*/api/v1/postcards/open', () => refusal(404, 'not_found')));
  renderApp('/card#token=old');

  await userEvent.click(await screen.findByRole('button', { name: 'Open the card' }));

  expect(await screen.findByText('No card behind this link')).toBeInTheDocument();
});
