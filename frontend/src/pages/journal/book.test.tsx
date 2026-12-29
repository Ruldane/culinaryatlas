import { screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { afterEach, beforeEach, expect, test, vi } from 'vitest';

import type { BookChange, BookPage } from '@/lib/api';
import { tagine } from '@/test/recipes';
import { renderApp } from '@/test/render';
import { ada, refusal, server, signedInAs } from '@/test/server';

const recipe = (slug: string, title: string, mine = false) => ({ slug, title, mine });
const BOOK: BookPage = {
  title: 'Ours',
  dedication: '',
  with_notes: true,
  recipes: [recipe('soup', 'Soup'), recipe('bread', 'Bread')],
  gone: 1,
  ideas: {
    mine: [recipe('soup', 'Soup', true), recipe('jam', 'Jam', true)],
    cooked: [recipe('jam', 'Jam', true)],
    favorites: [],
  },
};

let kept: BookChange[] = [];

beforeEach(() => {
  kept = [];
  signedInAs(ada);
  server.use(
    http.get('*/api/v1/me/book', () => HttpResponse.json(BOOK)),
    http.put('*/api/v1/me/book', async ({ request }) => {
      kept.push((await request.json()) as BookChange);
      return HttpResponse.json(BOOK);
    }),
  );
});

afterEach(() => {
  vi.restoreAllMocks();
});

test('a book is put in order, kept and printed', async () => {
  const printed = vi.fn();
  server.use(
    http.post('*/api/v1/me/book/pdf', async ({ request }) => {
      printed(await request.json());
      return new HttpResponse('%PDF', { headers: { 'Content-Type': 'application/pdf' } });
    }),
  );
  URL.createObjectURL = vi.fn(() => 'blob:book');
  URL.revokeObjectURL = vi.fn();
  const click = vi.spyOn(HTMLAnchorElement.prototype, 'click').mockImplementation(() => undefined);
  renderApp('/book');

  const pages = await screen.findByRole('region', { name: 'The pages' });
  expect(within(pages).getByText(/^One recipe has left/)).toBeInTheDocument();
  // Written and cooked: proposed once.
  await userEvent.click(screen.getByRole('button', { name: 'Add: Jam' }));
  await userEvent.click(within(pages).getByRole('button', { name: 'Move up: Jam' }));
  await userEvent.click(within(pages).getByRole('button', { name: 'Take out: Soup' }));
  await userEvent.click(screen.getByRole('checkbox', { name: /^Print the notes/ }));
  await userEvent.click(screen.getByRole('button', { name: 'Print the book (PDF)' }));

  expect(await screen.findByText('Your book is in your downloads.')).toBeInTheDocument();
  expect(kept).toEqual([
    { title: 'Ours', dedication: '', with_notes: false, slugs: ['jam', 'bread'] },
  ]);
  expect(printed).toHaveBeenCalledWith({ language: 'en' });
  expect(click).toHaveBeenCalledOnce();
});

test('a link brings a recipe, and a refusal keeps what was written', async () => {
  server.use(
    http.get('*/api/v1/recipes/chicken-tagine', () => HttpResponse.json(tagine)),
    http.put('*/api/v1/me/book', () => refusal(404, 'not_printable')),
  );
  renderApp('/book?recipe=chicken-tagine');

  const pages = await screen.findByRole('region', { name: 'The pages' });
  await waitFor(() => {
    expect(within(pages).getAllByRole('listitem')).toHaveLength(3);
  });
  await userEvent.type(screen.getByLabelText(/^A few words/), 'For Mina');
  await userEvent.click(screen.getByRole('button', { name: 'Keep the book' }));

  expect(await screen.findByRole('alert')).toHaveTextContent(/another cook/);
  expect(screen.getByLabelText(/^A few words/)).toHaveValue('For Mina');
});
