import { screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { expect, test } from 'vitest';

import type { ImportedPage } from '@/lib/api';
import { renderApp } from '@/test/render';
import { ada, refusal, server, signedInAs } from '@/test/server';

const waiting: ImportedPage = {
  id: 'i1',
  page: 'Cookbook:Ratatouille',
  country_code: 'FR',
  status: 'waiting',
  reason: null,
  recipe_id: null,
  in_review: false,
  updated_at: '2026-01-02T10:00:00Z',
};

function openImports(items: ImportedPage[]) {
  signedInAs({ ...ada, role: 'administrator' });
  server.use(
    http.get('*/api/v1/countries', () =>
      HttpResponse.json({
        items: [{ code: 'FR', name: 'France', continent: 'Europe', recipe_count: 0 }],
      }),
    ),
    http.get('*/api/v1/admin/imports', () => HttpResponse.json({ items })),
  );
  renderApp('/admin/imports');
}

async function fill(pages: string) {
  await userEvent.type(await screen.findByLabelText('Pages, one per line'), pages);
  await screen.findByRole('option', { name: 'France' });
  await userEvent.selectOptions(screen.getByLabelText('Country of these recipes'), 'FR');
  await userEvent.click(screen.getByRole('button', { name: 'Import these pages' }));
}

test('pages are sent one by one, without the empty lines', async () => {
  openImports([]);
  let sent: unknown;
  server.use(
    http.post('*/api/v1/admin/imports', async ({ request }) => {
      sent = await request.json();
      return HttpResponse.json({ items: [waiting] }, { status: 202 });
    }),
  );

  await fill('Cookbook:Ratatouille{Enter}{Enter}Cookbook:Cassoulet');

  expect(await screen.findByText('Being read')).toBeInTheDocument();
  expect(sent).toEqual({ pages: ['Cookbook:Ratatouille', 'Cookbook:Cassoulet'], country: 'FR' });
});

test('each page says what became of it', async () => {
  openImports([
    { ...waiting, status: 'staged', recipe_id: 'r1', in_review: true },
    { ...waiting, id: 'i2', page: 'Cookbook:Cassoulet', status: 'refused', reason: 'no_method' },
  ]);

  const list = within(await screen.findByRole('region', { name: 'Imported pages' }));
  expect(await list.findByRole('link', { name: 'Read and decide' })).toHaveAttribute(
    'href',
    '/admin/reviews/r1',
  );
  expect(list.getByText('The page has no steps.')).toBeInTheDocument();
});

test('another source is explained beside the pages', async () => {
  openImports([]);
  server.use(
    http.post('*/api/v1/admin/imports', () => refusal(422, 'source_not_allowed', ['pages'])),
  );

  await fill('Cookbook:Ratatouille');

  expect(await screen.findByLabelText('Pages, one per line')).toHaveAccessibleDescription(
    /pages of the Wikibooks Cookbook/,
  );
});
