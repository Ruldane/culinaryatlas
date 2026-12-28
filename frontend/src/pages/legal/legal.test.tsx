import { screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { expect, test } from 'vitest';

import { texts as french } from '@/i18n/fr';
import { texts as english } from '@/i18n/en';
import { renderApp } from '@/test/render';

import server from '../../../../backend/app/modules/privacy/retention.py?raw';

test('every page leads to the privacy page and to the rules, marked as drafts', async () => {
  renderApp('/');

  await userEvent.click(await screen.findByRole('link', { name: 'Privacy' }));
  expect(await screen.findByRole('heading', { level: 1 })).toHaveTextContent('Privacy');
  expect(screen.getByText(/^Draft\./)).toBeVisible();
  expect(screen.getByRole('link', { name: 'Copy or delete my data' })).toBeVisible();

  await userEvent.click(screen.getByRole('link', { name: 'House rules' }));
  expect(await screen.findByRole('heading', { name: 'With food' })).toBeVisible();
  expect(screen.getByText(/^Draft\./)).toBeVisible();
});

test('the page promises the delays that the server keeps', () => {
  const days = (name: string) =>
    new RegExp(`^${name} = timedelta\\(days=(.+)\\)$`, 'm').exec(server)?.[1];

  expect([days('ASSISTANT'), days('NEWS'), days('CLOSED_REPORTS'), days('DECISIONS')]).toEqual([
    '180',
    '90',
    '365',
    '2 * 365',
  ]);
  expect(english['privacy.time.assistant']).toContain('180 days');
  expect(french['privacy.time.assistant']).toContain('180 jours');
  expect(english['privacy.time.news']).toContain('90 days');
  expect(french['privacy.time.news']).toContain('90 jours');
  expect(english['privacy.time.reports']).toMatch(/one year .* two years/);
  expect(french['privacy.time.reports']).toMatch(/un an .* deux ans/);
});
