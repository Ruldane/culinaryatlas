import { screen } from '@testing-library/react';
import { http, HttpResponse } from 'msw';
import { beforeEach, expect, test } from 'vitest';

import type { SiteStatus } from '@/lib/api';
import { renderApp } from '@/test/render';
import { ada, server, signedInAs } from '@/test/server';

const quiet: SiteStatus = {
  problems: [],
  work_waiting: 0,
  work_failed: 0,
  failures: [],
  ai_calls: 12,
  ai_calls_failed: 1,
  ai_spent: '0.4261',
  ai_budget: '2',
  people: 1234,
  recipes: 57,
  recipes_without_vectors: 0,
  reviews_waiting: 3,
  reports_waiting: 0,
  appeals_waiting: 0,
};

function show(status: SiteStatus) {
  server.use(http.get('*/api/v1/admin/status', () => HttpResponse.json(status)));
  renderApp('/admin/status');
}

beforeEach(() => {
  signedInAs({ ...ada, role: 'administrator' });
});

test('a quiet site says so, with its numbers and where to act', async () => {
  show(quiet);

  expect(await screen.findByText('Nothing needs you.')).toBeInTheDocument();
  expect(screen.getByText('$0.43 of $2')).toBeInTheDocument();
  expect(screen.getByText('1234')).toBeInTheDocument();
  expect(screen.getByRole('link', { name: 'Recipes to review' })).toHaveAttribute(
    'href',
    '/admin/reviews',
  );
});

test('problems are said in words, with the work that was given up', async () => {
  const failures = [
    { kind: 'accounts.send_recovery', error: 'SMTPException', failed_at: '2026-12-28T10:00:00Z' },
  ];
  show({ ...quiet, problems: ['work_late', 'work_failed'], work_failed: 1, failures });

  expect(await screen.findByText(/The worker is stopped/)).toBeInTheDocument();
  expect(screen.getByText(/accounts.send_recovery: SMTPException/)).toBeInTheDocument();
  expect(screen.queryByText('Nothing needs you.')).not.toBeInTheDocument();
});
